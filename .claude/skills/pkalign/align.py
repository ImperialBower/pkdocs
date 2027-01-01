#!/usr/bin/env python3
"""Check that the documentation of the ImperialBower repositories agrees.

Reads each repository at its fetched default branch on origin, so a stale local
checkout never decides the answer. It fetches, and it changes nothing else: no
pull, no checkout, no edits. A repository with no checkout beside pkdocs is
cloned into a temporary folder that is removed at the end.

    align.py              check origin's default branch of every repository
    align.py --worktree   check uncommitted and unpushed work where the checkout
                          is on the default branch and not behind; else origin
    align.py --only a,b   report on these repositories only (all are still read)

Exit: 0 aligned, 1 misaligned, 2 a repository could not be checked.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PurePosixPath
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
PKDOCS = HERE.parents[2]
ENV = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0")
NUMBERING = "reference/epic-numbering.md"
DOC_DIRS = ("concepts/", "specs/", "reference/")

# Records of what was true at the time. Never judged against today.
HISTORY = re.compile(
    r"(^|/)(CHANGELOG|DEVLOG|DIARY[^/]*|log)\.md$|(^|/)(audits|releases|defects|sessions|superpowers|huxley|notes)/", re.I)
# What a reader or an agent takes as current.
LIVE = re.compile(
    r"^[^/]+\.md$|^docs/(BACKLOG|EPICS|TECHNICAL_DEBT)\.md$|^\.okf/|^\.claude/skills/.*\.md$|^\.github/.*\.md$")
EPIC_FILE = re.compile(r"^docs/(?:epics/)?EPIC-(\d+)[^/]*\.md$")


def run(args, cwd=None, stdin=None, timeout=180):
    return subprocess.run(args, cwd=cwd, input=stdin, capture_output=True, env=ENV, timeout=timeout)


def git(cwd, *args, stdin=None):
    done = run(["git", *args], cwd=cwd, stdin=stdin)
    if done.returncode:
        raise RuntimeError(done.stderr.decode("utf8", "replace").strip() or f"git {args[0]} failed")
    return done.stdout


def text(cwd, *args):
    return git(cwd, *args).decode("utf8", "replace").strip()


class Repo:
    """One repository's file list and markdown, at the revision being checked."""

    def __init__(self, spec, org, temp, worktree):
        self.name = spec["name"]
        self.epics = spec.get("epics")
        self.own_through = spec.get("own_through", -1)
        self.pointer = spec.get("pointer", self.name != "pkdocs")
        self.error, self.state, self.source, self.shallow = None, "", "", False
        self.paths, self.docs = set(), {}
        try:
            self._load(org, temp, worktree)
        except (RuntimeError, OSError, subprocess.TimeoutExpired) as err:
            self.error = str(err).splitlines()[0]

    def _load(self, org, temp, worktree):
        url = f"https://github.com/{org}/{self.name}"
        self.dir = PKDOCS if self.name == "pkdocs" else PKDOCS.parent / self.name
        if (self.dir / ".git").exists():
            remote = text(self.dir, "remote", "get-url", "origin")
            if not re.search(rf"[/:]{re.escape(org)}/{re.escape(self.name)}(\.git)?/?$", remote, re.I):
                raise RuntimeError(f"{self.dir} has another origin: {remote}")
            git(self.dir, "fetch", "-q", "origin")
            head = text(self.dir, "ls-remote", "--symref", "origin", "HEAD")
            found = re.search(r"refs/heads/(\S+)\s+HEAD", head)
            if not found:
                raise RuntimeError("origin has no default branch")
            branch = found.group(1)
            ref = f"origin/{branch}"
            here = text(self.dir, "rev-parse", "--abbrev-ref", "HEAD")
            ahead, behind = map(int, text(self.dir, "rev-list", "--left-right", "--count", f"HEAD...{ref}").split())
            dirty = len(text(self.dir, "status", "--porcelain").splitlines())
            bits = [] if here == branch else [f"on {here}"]
            bits += [f"{n} {word}" for n, word in ((behind, "behind"), (ahead, "ahead"), (dirty, "uncommitted")) if n]
            self.state = ", ".join(bits) or "up to date"
            if worktree and here == branch and not behind:
                self.source = "working tree"
                names = git(self.dir, "ls-files", "-z", "-co", "--exclude-standard").decode("utf8", "replace")
                self.paths = {n for n in names.split("\0") if n and (self.dir / n).is_file()}
                self.docs = {n: (self.dir / n).read_text("utf8", "replace") for n in self.paths if n.endswith(".md")}
                return
        else:
            self.dir, self.shallow, ref = Path(temp) / self.name, True, "HEAD"
            self.state = "no checkout, read from a temporary clone"
            git(None, "clone", "-q", "--bare", "--depth", "1", url, str(self.dir))
        self.source = f"{ref} {text(self.dir, 'rev-parse', '--short', ref)}"
        names = git(self.dir, "ls-tree", "-r", "-z", "--name-only", ref).decode("utf8", "replace")
        self.paths = {n for n in names.split("\0") if n}
        wanted = sorted(n for n in self.paths if n.endswith(".md") and "\n" not in n)
        out = git(self.dir, "cat-file", "--batch", stdin="".join(f"{ref}:{n}\n" for n in wanted).encode())
        at = 0
        for name in wanted:
            end = out.index(b"\n", at)
            header = out[at:end].split()
            size = int(header[-1])
            self.docs[name] = out[end + 1:end + 1 + size].decode("utf8", "replace")
            at = end + size + 2

    def exists(self, path):
        path = path.strip("/")
        return not path or path in self.paths or any(p.startswith(path + "/") for p in self.paths)

    def epic_files(self):
        found = defaultdict(list)
        for path in sorted(self.paths):
            match = EPIC_FILE.match(path)
            if match and int(match.group(1)) > self.own_through:
                found[int(match.group(1))].append(path)
        return found


def span(value):
    low, _, high = value.partition("-")
    return range(int(low), int(high or low) + 1)


class Check:
    def __init__(self, config, repos):
        self.config, self.repos = config, repos
        self.org = config["org"]
        self.fails, self.notes = [], []

    def fail(self, repo, where, what):
        self.fails.append((repo, where, what))

    def note(self, repo, where, what):
        self.notes.append((repo, where, what))

    def index(self):
        """Every pkdocs document is indexed, has its header, and links to files that exist."""
        docs = self.repos["pkdocs"]
        index = docs.docs.get("INDEX.md", "")
        linked = set(re.findall(r"\]\(((?:concepts|specs|reference)/[^)#]+)", index))
        present = {p for p in docs.paths if p.startswith(DOC_DIRS)}
        for path in sorted(present - linked):
            self.fail("pkdocs", path, "not in INDEX.md")
        for path in sorted(linked - present):
            self.fail("pkdocs", "INDEX.md", f"links to {path}, which does not exist")
        for path in sorted(p for p in present if p.endswith(".md")):
            missing = [k for k in ("Written", "Read against", "State") if f"- **{k}:**" not in docs.docs[path]]
            if missing:
                self.fail("pkdocs", path, "header line missing: " + ", ".join(missing))
        for path, body in docs.docs.items():
            for target in re.findall(r"\]\(([^)\s]+)\)", re.sub(r"```.*?```", "", body, flags=re.S)):
                if re.match(r"[a-z]+:|#", target):
                    continue
                joined = os.path.normpath(str(PurePosixPath(path).parent / unquote(target.split("#")[0])))
                if joined.startswith("..") or not docs.exists(joined):
                    self.fail("pkdocs", path, f"dead relative link: {target}")

    def pointers(self):
        for repo in self.repos.values():
            if not repo.pointer:
                continue
            live = "\n".join(body for path, body in repo.docs.items() if LIVE.search(path) and not HISTORY.search(path))
            if "pkdocs" not in live:
                self.fail(repo.name, "-", "no live document points to pkdocs")
            elif repo.epics and "epic-numbering.md" not in live:
                self.fail(repo.name, "-", f"no live document links to pkdocs {NUMBERING}")

    def epics(self):
        policy = self.repos["pkdocs"].docs.get(NUMBERING)
        if policy is None:
            self.fail("pkdocs", NUMBERING, "missing, so EPIC numbers were not checked")
            return
        shared = [r for r in self.repos.values() if r.epics == "shared"]
        files = {r.name: r.epic_files() for r in shared}

        registered = set()
        for line in policy.splitlines():
            if line.startswith("- ") and not line.startswith("- Future"):
                for low, high in re.findall(r"EPIC-(\d+)`?\**\s*(?:through|–|to)\s*`?\**EPIC-(\d+)", line):
                    registered.update(range(int(low), int(high) + 1))
                registered.update(int(n) for n in re.findall(r"EPIC-(\d+)", line))
        known = {n: item for item in self.config["known_overlaps"] for n in span(item["epics"])}
        users = defaultdict(list)
        for name, numbers in files.items():
            for number, paths in numbers.items():
                users[number].append(name)
                if number not in registered:
                    self.fail(name, paths[0], f"EPIC-{number} is in no block of pkdocs {NUMBERING}")
        for number, names in sorted(users.items()):
            if len(names) > 1 and not set(names) <= set(known.get(number, {}).get("repos", [])):
                self.fail(", ".join(names), "-", f"EPIC-{number} is used by more than one repository")

        rows = re.findall(r"^\| *`?([\w.-]+)`? *\|[^|]*?EPIC-(\d+)", policy, re.M)
        for name in files:
            row = next((int(n) for who, n in rows if who == name), None)
            if row is None:
                continue
            taken = [n for n in files[name] if n >= row and n // 10 == row // 10]
            if taken:
                self.fail("pkdocs", NUMBERING, f"next free for {name} is EPIC-{row}, but {name} has EPIC-{max(taken)}")

        for item in self.config["known_overlaps"]:
            if not item.get("pointer"):
                continue
            here, owner = item["repos"]
            for number in span(item["epics"]):
                closed = any("-CLOSED" in p for p in files.get(owner, {}).get(number, []))
                for path in files.get(here, {}).get(number, []):
                    status = re.search(r"^\*\*Status:\*\* *(\w+)", self.repos[here].docs[path], re.M)
                    if closed and status and status.group(1) not in ("Complete", "Closed", "Shipped"):
                        self.fail(here, path, f"says {status.group(1)}, but {owner} has closed EPIC-{number}")

    def names(self):
        """Old repository names and the old numbering registry, in live documents."""
        for repo in self.repos.values():
            for path, body in repo.docs.items():
                if not LIVE.search(path) or HISTORY.search(path) or path.startswith(".claude/skills/pkalign/"):
                    continue
                lines = body.splitlines()
                for number, line in enumerate(lines, 1):
                    for old, new in self.config["renamed"].items():
                        if re.search(rf"\b{re.escape(old)}\b", line) and not re.search(r"\b(was|were|renamed?)\b", line, re.I):
                            self.fail(repo.name, f"{path}:{number}", f"{old} is now {new}")
                    near = " ".join(lines[max(0, number - 2):number + 2])
                    if (re.search(r"pkcore.{0,12}ROADMAP\.md", line) and re.search(r"number|regist|\bfree\b", near, re.I)
                            and "pkdocs" not in near):
                        self.note(repo.name, f"{path}:{number}", "may still name pkcore's ROADMAP.md as the EPIC registry")

    def links(self, pool):
        """Links between the repositories. Checked against file lists, not over HTTP."""
        pattern = re.compile(rf"https://github\.com/{self.org}/([\w.-]+?)(?:\.git)?(?=[/)\s\"'`>#,;:]|\.?$|\.\s)"
                             rf"(?:/(?:blob|tree)/([^/\s)]+)(?:/([^\s)>\"'`#]*))?)?", re.M | re.I)
        unknown = defaultdict(set)
        for repo in self.repos.values():
            for path, body in repo.docs.items():
                if HISTORY.search(path):
                    continue
                for match in pattern.finditer(body):
                    name, ref, target = match.groups()
                    where = f"{path}:{body.count(chr(10), 0, match.start()) + 1}"
                    other = self.repos.get(name)
                    if other is None:
                        unknown[name].add((repo.name, where))
                    elif ref in ("main", "HEAD") and target:
                        target = unquote(target).rstrip(".,;:")
                        if not other.error and not other.exists(target):
                            self.fail(repo.name, where, f"dead link: {name}/{target}")
        names = sorted(set(unknown) | set(self.config["planned"]))
        found = dict(zip(names, pool.map(self.on_github, names)))
        for name in names:
            if found[name] is None:
                self.note("-", "-", f"could not ask GitHub whether {name} exists")
            elif not found[name]:
                for repo, where in sorted(unknown.get(name, ())):
                    self.fail(repo, where, f"links to {name}, which does not exist")
            elif name in self.config["planned"]:
                self.fail("pkdocs", "repos.json", f"{name} now exists: move its spec there and list it under repos")

    def on_github(self, name):
        try:
            done = run(["git", "ls-remote", "-q", f"https://github.com/{self.org}/{name}", "HEAD"], timeout=30)
        except subprocess.TimeoutExpired:
            return None
        if done.returncode == 0:
            return True
        return False if b"not found" in done.stderr.lower() else None

    def drift(self):
        """How far each repository has moved since a pkdocs document was read against it."""
        docs = self.repos["pkdocs"]
        for path in sorted(p for p in docs.docs if p.startswith(DOC_DIRS)):
            line = re.search(r"^- \*\*Read against:\*\*(.*)$", docs.docs[path], re.M)
            for name, commit in re.findall(r"([\w.-]+) `([0-9a-f]{7,40})`", line.group(1) if line else ""):
                repo = self.repos.get(self.config["renamed"].get(name, name))
                if repo is None or repo.error or repo.shallow:
                    self.note("pkdocs", path, f"read against {name} {commit}; not compared")
                    continue
                try:
                    tip = "HEAD" if repo.source == "working tree" else repo.source.split()[0]
                    count = int(text(repo.dir, "rev-list", "--count", "--no-merges", f"{commit}..{tip}"))
                except RuntimeError:
                    self.fail("pkdocs", path, f"read against {name} {commit}, which is not in {repo.name}")
                    continue
                if count:
                    self.note("pkdocs", path, f"{repo.name} has {count} commits since {commit}")


def show(title, rows):
    print(f"\n## {title} ({len(rows)})")
    for repo, where, what in sorted(set(rows)):
        print(f"- [{repo}] {'' if where == '-' else where + ' — '}{what}")


def main():
    args = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    args.add_argument("--worktree", action="store_true", help="check local work where the checkout is current")
    args.add_argument("--only", default="", help="comma-separated repositories to report on")
    args = args.parse_args()
    config = json.loads((HERE / "repos.json").read_text("utf8"))
    only = {n for n in args.only.split(",") if n}
    strange = only - {r["name"] for r in config["repos"]}
    if strange:
        sys.exit(f"not in repos.json: {', '.join(sorted(strange))}")

    with tempfile.TemporaryDirectory(prefix="align-") as temp, ThreadPoolExecutor(8) as pool:
        loaded = pool.map(lambda spec: Repo(spec, config["org"], temp, args.worktree), config["repos"])
        repos = {repo.name: repo for repo in loaded}
        print("## Repositories\n\n| Repo | Checked | Local checkout |\n|---|---|---|")
        for repo in repos.values():
            print(f"| {repo.name} | {'NOT CHECKED: ' + repo.error if repo.error else repo.source} | {repo.state or '-'} |")
        broken = [r for r in repos.values() if r.error]
        if repos["pkdocs"].error:
            sys.exit(2)
        check = Check(config, {n: r for n, r in repos.items() if not r.error})
        check.index()
        check.pointers()
        check.epics()
        check.names()
        for repo in broken:  # so a link to it is not reported as a link to nowhere
            check.repos[repo.name] = repo
        check.links(pool)
        check.drift()

    def chosen(rows):
        return [r for r in rows if not only or only & set(r[0].split(", "))]
    fails, notes = chosen(check.fails), chosen(check.notes)
    show("Misaligned", fails)
    show("To judge", notes)
    if broken:
        print(f"\nIncomplete: {len(broken)} of {len(repos)} repositories were not checked.")
    print("\nResult: " + ("misaligned" if fails else "incomplete" if broken else "aligned"))
    sys.exit(1 if fails else 2 if broken else 0)


if __name__ == "__main__":
    main()
