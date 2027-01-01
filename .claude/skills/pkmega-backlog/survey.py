#!/usr/bin/env python3
"""Collect the signs of open work in every ImperialBower repository.

Uses /pkalign's repository list and loader, so it reads each repository at its
fetched default branch on origin and changes no checkout. It reports facts; it
does not decide what is open.

    survey.py                     survey every repository
    survey.py --only a,b          survey these only
    survey.py --show repo:path    print one file as it is on origin
    survey.py --markers repo      list a repository's TODO markers

Exit: 0 complete, 2 a repository or its GitHub data could not be read.
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ALIGN = HERE.parent / "pkalign"
sys.path.insert(0, str(ALIGN))
from align import HISTORY, PKDOCS, Repo, run, text  # noqa: E402

PLANS = {
    "Backlog": re.compile(r"^(docs/)?BACKLOG\.md$", re.I),
    "Goal": re.compile(r"^(docs/|docs/epics/)?GOALS?\.md$", re.I),
    "Debt": re.compile(r"^(docs/)?(TECHNICAL_DEBT|TECH_DEBT|DEBT)\.md$", re.I),
    "Roadmap": re.compile(r"^(docs/)?(ROADMAP|TODO|PLAN|EPICS|known-issues)\.md$", re.I),
}
EPIC = re.compile(r"^docs/(?:epics/)?(EPIC[-_][^/]+)\.md$")
STATUS = re.compile(r"^[>\-* ]*\*\*Status:?\s*(.*)$", re.M | re.I)
CLOSED = re.compile(r"\W*(complete|shipped|done|closed|merged|superseded|built and released|spike complete|out of scope)\b", re.I)
ROW_OPEN = re.compile(r"planned|not started|not built|in progress|partial|open|pending|deferred|blocked|todo|proposed|◻|⬜|🔒|⏳", re.I)
ROW_DONE = re.compile(r"done|complete|shipped|landed|closed|merged|✅|☑", re.I)
MARKERS = ["grep", "-nIwE", "TODO|FIXME|HACK|XXX|BUG"]
NOT_SOURCE = ["--", ":!*.md", ":!*.lock", ":!*lock.json", ":!*.min.js", ":!*rustfmt.toml", ":!vendor", ":!node_modules", ":!dist"]
MANIFEST = re.compile(r"(^|/)(Cargo\.toml|pyproject\.toml|package\.json)$")
OLD = re.compile(r"(^|/)(vendor|node_modules|target|spikes|examples)/")


def ref(repo):
    return repo.source.split()[0]


def grep_markers(repo):
    done = run(["git", *MARKERS, ref(repo), *NOT_SOURCE], cwd=repo.dir)
    if done.returncode > 1:  # 1 is "no match"
        raise RuntimeError(done.stderr.decode("utf8", "replace").strip())
    return [line.split(":", 1)[1].strip()[:180] for line in done.stdout.decode("utf8", "replace").splitlines()]


def epic_status(path, body):
    """(closed, what the document says). Closed only when it says so in words."""
    if "-CLOSED" in path:
        return True, "closed"
    said = STATUS.search(body)
    if said:
        words = said.group(1).replace("**", "").strip()
        return bool(CLOSED.match(words)), words[:150]
    section = re.search(r"^## (?:Implementation )?Status\b.*?$(.*?)(?=^## |\Z)", body, re.M | re.S)
    if section:
        rows = [r for r in section.group(1).splitlines() if r.startswith("|")][2:]
        still = sum(bool(ROW_OPEN.search(r)) for r in rows)
        done = sum(bool(ROW_DONE.search(r)) and not ROW_OPEN.search(r) for r in rows)
        if rows:
            return done == len(rows), f"status table: {done} done, {still} open, {len(rows) - done - still} unclear"
    return False, "no status given"


def github(org, name):
    """Visibility, open issues and open pull requests; None for what gh could not say."""
    def ask(*args):
        try:
            done = run(["gh", *args], timeout=60)
        except (OSError, subprocess.TimeoutExpired):
            return None
        return json.loads(done.stdout) if done.returncode == 0 else None
    slug = f"{org}/{name}"
    seen = ask("repo", "view", slug, "--json", "visibility")
    return (seen and seen["visibility"],
            ask("issue", "list", "-R", slug, "--state", "open", "--limit", "200", "--json", "number,title"),
            ask("pr", "list", "-R", slug, "--state", "open", "--limit", "100", "--json", "number,title"))


def last_read():
    """The commit each repository was at when BACKLOG.md was last written."""
    path = PKDOCS / "BACKLOG.md"
    body = path.read_text("utf8") if path.exists() else ""
    return dict(re.findall(r"^\| *([\w.-]+) *\| *`([0-9a-f]{7,40})` *\|", body, re.M))


def versions(repo, names):
    """The repository's own version, and the versions of family packages it asks for."""
    own, pins = None, []
    for path in sorted((p for p in repo.paths if MANIFEST.search(p) and not OLD.search(p)), key=lambda p: (p.count("/"), p)):
        body = text(repo.dir, "show", f"{ref(repo)}:{path}")
        found = re.search(r'^\s*"?version"?\s*[=:]\s*"([^"]+)"', body, re.M)
        if own is None and found:
            own = found.group(1)
        for name in names:
            crate = re.escape(name.removesuffix(".rs"))
            for line in re.findall(rf'^\s*"?{crate}"?\s*[=:]\s*(.+)$', body, re.M):
                pins.append(f"{path}: {name.removesuffix('.rs')} = {line.strip()[:110]}")
    return own, pins


def report(repo, seen, before, names):
    visibility, issues, pulls = seen
    now = repo.source.split()[-1]
    out = [f"\n## {repo.name}", f"- Read at: {repo.source}; local checkout: {repo.state}"]
    if visibility != "PUBLIC":
        out.append(f"- **{visibility or 'VISIBILITY UNKNOWN'}: do not write its items to BACKLOG.md**")
    old = before.get(repo.name)
    if old:
        same = now.startswith(old) or old.startswith(now)
        out.append(f"- Since the last BACKLOG.md: {'no new commits' if same else f'moved from {old}'}")
    own, pins = versions(repo, [n for n in names if n != repo.name])
    out.append(f"- Version: {own or 'none'}")
    out += [f"- Pin: {pin}" for pin in pins]
    for kind, pattern in PLANS.items():
        for path in sorted(p for p in repo.docs if pattern.match(p)):
            line = f"- {kind}: {path}, {len(re.findall(r'^ *[-*] \[ \]', repo.docs[path], re.M))} unticked boxes"
            if not repo.shallow:
                commit, day = text(repo.dir, "log", "-1", "--format=%h %cs", ref(repo), "--", path).split()
                since = text(repo.dir, "rev-list", "--count", "--no-merges", f"{commit}..{ref(repo)}")
                line += f", last edited {day}, {since} commits since"
            out.append(line)
    if not any(line.startswith("- Backlog:") for line in out):
        out.append("- Backlog: none")
    log = next((repo.docs[p] for p in ("CHANGELOG.md", "docs/CHANGELOG.md") if p in repo.docs), "")
    waiting = re.search(r"^## \[?(?:Unreleased|Next)\b.*?$(.*?)(?=^## |\Z)", log, re.M | re.S | re.I)
    if waiting and re.search(r"^\s*[-*] ", waiting.group(1), re.M):
        out.append(f"- Unreleased in the changelog: {len(re.findall(r'^[-*] ', waiting.group(1), re.M))} entries")
    closed = []
    for path, body in sorted(repo.docs.items()):
        match = EPIC.match(path)
        if not match or HISTORY.search(path):
            continue
        shut, words = epic_status(path, body)
        if shut:
            closed.append(match.group(1).split("_")[0])
        else:
            out.append(f"- EPIC: {path} — {words}")
    if closed:
        out.append(f"- Closed EPICs, by their own status: {', '.join(closed)}")
    marks = grep_markers(repo)
    if len(marks) <= 10:
        out += [f"- Marker: {m}" for m in marks]
    else:
        out.append(f"- Markers: {len(marks)}; list them with --markers {repo.name}")
    for label, rows in (("Issue", issues), ("Pull request", pulls)):
        if rows is None:
            out.append(f"- {label}s: NOT CHECKED, gh gave no answer")
        else:
            out += [f"- {label} #{r['number']}: {r['title']}" for r in rows]
    print("\n".join(out))


def main():
    args = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    args.add_argument("--only", default="", help="comma-separated repositories")
    args.add_argument("--show", metavar="REPO:PATH", help="print one file as it is on origin")
    args.add_argument("--markers", metavar="REPO", help="list a repository's markers")
    args = args.parse_args()
    config = json.loads((ALIGN / "repos.json").read_text("utf8"))
    names = [spec["name"] for spec in config["repos"]]
    show, _, path = (args.show or "").partition(":")
    only = {n for n in (show or args.markers or args.only).split(",") if n}
    if only - set(names):
        sys.exit(f"not in repos.json: {', '.join(sorted(only - set(names)))}")
    specs = [spec for spec in config["repos"] if not only or spec["name"] in only]

    with tempfile.TemporaryDirectory(prefix="backlog-") as temp, ThreadPoolExecutor(8) as pool:
        repos = list(pool.map(lambda spec: Repo(spec, config["org"], temp, False), specs))
        if args.show or args.markers:
            repo = repos[0]
            if repo.error:
                sys.exit(f"{repo.name}: {repo.error}")
            if args.markers:
                print("\n".join(grep_markers(repo)))
            elif path in repo.paths:
                print(text(repo.dir, "show", f"{ref(repo)}:{path}"))
            else:
                sys.exit(f"{repo.name} has no {path} on origin")
            return
        seen = dict(zip(names if not only else [r.name for r in repos],
                        pool.map(lambda r: github(config["org"], r.name), repos)))
        before, missing = last_read(), []
        for repo in repos:
            if repo.error:
                missing.append(repo.name)
                print(f"\n## {repo.name}\n- NOT READ: {repo.error}")
                continue
            if None in seen[repo.name]:
                missing.append(repo.name)
            report(repo, seen[repo.name], before, names)
    print(f"\nPlanned repositories, not created: {', '.join(config['planned'])}")
    print(f"\nResult: {'incomplete: ' + ', '.join(missing) if missing else 'complete'}, {len(repos)} repositories")
    sys.exit(2 if missing else 0)


if __name__ == "__main__":
    main()
