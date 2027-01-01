#!/usr/bin/env python3
"""Measure the security controls of every ImperialBower repository.

Uses /pkalign's repository list and loader, so it reads each repository at its
fetched default branch on origin. GitHub's settings are read with GET requests
through gh. It changes no checkout and no setting, and prints no secret.

    scan.py                     every repository
    scan.py --only a,b          these only
    scan.py --show repo:path    print one file as it is on origin

A Rust repository with no committed Cargo.lock is resolved in a temporary copy,
which only adds to Cargo's own registry cache.

`npm audit` sends the names and versions in a package-lock.json to the npm
registry, so it is not run for a repository that is not public.

Exit: 0 every control was read, 2 something was not.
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
ALIGN = Path(__file__).resolve().parent.parent / "pkalign"
sys.path.insert(0, str(ALIGN))
from align import PKDOCS, Repo, run, text  # noqa: E402

ADVISORIES = "https://github.com/RustSec/advisory-db"
PASS, FAIL, NA, UNKNOWN = "pass", "FAIL", "n/a", "UNKNOWN"
LEVELS = ["Open", "Basic", "Guarded", "Hardened", "Verified"]

WORKFLOW = re.compile(r"^\.github/workflows/[^/]+\.ya?ml$")
ACTION = re.compile(r"^\.github/actions/.+/action\.ya?ml$")
USES = re.compile(r"^\s*(?:-\s*)?uses:\s*['\"]?([^\s'\"#]+)", re.M)
# Text that anyone who opens an issue or a pull request controls.
UNTRUSTED = re.compile(
    r"\$\{\{[^}]*(github\.head_ref|github\.event\.[\w.\[\]*]*(title|body|message|head\.ref|head\.label|head_branch|page_name|email|name\b))[^}]*\}\}")
PIPE_SHELL = re.compile(r"\b(?:curl|wget)\b[^\n#]*\|\s*(?:sudo\s+)?(?:ba|z)?sh\b")
PUBLISH = re.compile(r"\b(?:cargo|npm|uv|poetry) publish\b|maturin (?:publish|upload)|twine upload|gh-action-pypi-publish|command:\s*(?:upload|publish)\b")
AUDIT = re.compile(r"cargo[- ](?:audit|deny)|npm audit|pip-audit|osv-scanner|rustsec/audit-check|dependency-review-action|security-scan")
SECRETS = re.compile(r"\b(gitleaks|betterleaks|trufflehog|detect-secrets)\b", re.I)
PAID = re.compile(r"upgrade to github", re.I)
STORED_TOKEN = re.compile(r"secrets\.(?!GITHUB_TOKEN\b)(\w+)")
ADVISORY = re.compile(r"RUSTSEC-\d{4}-\d{4}")


def ref(repo):
    return repo.source.split()[0]


def show(repo, path):
    return text(repo.dir, "show", f"{ref(repo)}:{path}")


def uncommented(body):
    return "\n".join(line for line in body.splitlines() if not line.lstrip().startswith("#"))


def api(path):
    """(data, error). A 204 gives (True, None)."""
    try:
        done = run(["gh", "api", path], timeout=45)
    except (OSError, subprocess.TimeoutExpired) as err:
        return None, str(err).splitlines()[0]
    out = done.stdout.decode("utf8", "replace").strip()
    try:
        data = json.loads(out) if out else None
    except ValueError:
        data = None
    if done.returncode == 0:
        return (True if data is None else data), None
    message = data.get("message") if isinstance(data, dict) else None
    return None, message or (done.stderr.decode("utf8", "replace").strip().splitlines() or ["gh failed"])[0]


def run_blocks(body):
    """Each shell script of a workflow: (line number, text)."""
    lines, at = body.splitlines(), 0
    while at < len(lines):
        found = re.match(r"^(\s*)(?:-\s+)?run:\s*(.*)$", lines[at])
        if not found:
            at += 1
            continue
        start, column, script = at + 1, lines[at].index("run:"), [found.group(2)]
        at += 1
        while at < len(lines) and (not lines[at].strip() or len(lines[at]) - len(lines[at].lstrip()) > column):
            script.append(lines[at])
            at += 1
        yield start, "\n".join(script)


def some(items, limit=6):
    items = list(dict.fromkeys(items))
    return ", ".join(items[:limit]) + (f" and {len(items) - limit} more" if len(items) > limit else "")


class Scan:
    def __init__(self, repo, org):
        self.repo, self.slug = repo, f"repos/{org}/{repo.name}"
        self.rows, self.facts, self.files, self.visibility = [], [], {}, None

    def read(self):
        """The workflows and local actions, without their comment lines."""
        self.files = {p: uncommented(show(self.repo, p)) for p in sorted(self.repo.paths) if WORKFLOW.match(p) or ACTION.match(p)}

    def add(self, level, name, status, detail=""):
        self.rows.append((level, name, status, detail))

    def test(self, level, name, good, detail=""):
        self.add(level, name, PASS if good else FAIL, detail)

    def alerts(self, level, name, kind, off):
        """A GitHub alert list: is the feature on, and is anything open?"""
        rows, err = api(f"{self.slug}/{kind}/alerts?state=open&per_page=100")
        if err:
            is_off = re.search(r"disabled|no analysis found|not enabled|must be enabled", err, re.I)
            self.add(level, name, FAIL if is_off else UNKNOWN, off if is_off else err)
            return
        self.test(level, name, not rows, f"{len(rows)}{'+' if len(rows) == 100 else ''} open" if rows else "on, none open")
        for row in rows[:15]:
            if kind == "dependabot":
                what = f"{row['security_advisory']['severity']} {row['dependency']['package']['name']}: {row['security_advisory']['summary']}"
            elif kind == "code-scanning":
                what = f"{row['rule'].get('security_severity_level') or row['rule']['severity']} {row['rule']['description']}"
            else:
                what = row.get("secret_type_display_name", "secret")
            self.facts.append(f"Alert ({kind}): {what} {row['html_url']}")

    def github(self):
        meta, err = api(self.slug)
        self.visibility = meta["visibility"] if meta else None
        if err:
            self.add(1, "GitHub settings", UNKNOWN, err)
            return
        branch, features = meta["default_branch"], meta.get("security_and_analysis")

        def feature(level, name, key):
            if features is None:
                self.add(level, name, FAIL if meta["private"] and meta["permissions"]["admin"] else UNKNOWN,
                         "not offered to this private repository" if meta["private"] else "needs admin access to read")
            else:
                self.test(level, name, features.get(key, {}).get("status") == "enabled")

        self.alerts(1, "Dependabot alerts", "dependabot", "turned off")
        self.alerts(1, "Secret scanning", "secret-scanning", "turned off")
        scanner = next((m.group(1).lower() for b in self.files.values() if (m := SECRETS.search(b))), None)
        if scanner and self.rows[-1][2:] == (FAIL, "turned off"):
            self.rows[-1] = (1, "Secret scanning", PASS, f"off on GitHub, but CI runs {scanner}")
        feature(2, "Secret push protection", "secret_scanning_push_protection")

        # Rulesets and the older branch protection both count.
        rules, err = api(f"{self.slug}/rules/branches/{branch}")
        old, old_err = api(f"{self.slug}/branches/{branch}/protection")
        if err or (old_err and "not protected" not in old_err.lower()):
            for level, name in ((2, "No force push to main"), (2, "Pull request required"), (3, "Status checks required")):
                self.add(level, name, FAIL if PAID.search(err or old_err) else UNKNOWN,
                         "GitHub does not offer it on this plan" if PAID.search(err or old_err) else err or old_err)
        else:
            kinds, old = {r["type"] for r in rules}, old or {}
            self.test(2, "No force push to main", "non_fast_forward" in kinds
                      or (old and not old.get("allow_force_pushes", {}).get("enabled")))
            self.test(2, "Pull request required", "pull_request" in kinds or "required_pull_request_reviews" in old,
                      "administrators are exempt" if old and not old.get("enforce_admins", {}).get("enabled") else "")
            self.test(3, "Status checks required", "required_status_checks" in kinds or "required_status_checks" in old)

        private, err = api(f"{self.slug}/private-vulnerability-reporting")
        if self.visibility != "public":
            self.add(2, "Private vulnerability reports", NA, "not public")
        elif err:
            self.add(2, "Private vulnerability reports", UNKNOWN, err)
        else:
            self.test(2, "Private vulnerability reports", private["enabled"])

    def workflows(self):
        flows = {p: b for p, b in self.files.items() if WORKFLOW.match(p)}
        short = {p: p.removeprefix(".github/") for p in self.files}
        if not flows:
            for level, name in ((1, "No unsafe workflow trigger"), (1, "No script injection"), (2, "Read-only workflow token"),
                                (3, "Actions pinned by commit"), (3, "No curl piped to a shell")):
                self.add(level, name, NA, "no workflows")
            return
        risky = [short[p] for p, b in flows.items() if re.search(r"\b(pull_request_target|workflow_run)\b", b)]
        self.test(1, "No unsafe workflow trigger", not risky, f"read by hand: {some(risky)}" if risky else "")
        holes = [f"{short[p]} (step at `{s.strip().splitlines()[0][:50] if s.strip() else 'run'}`)"
                 for p, b in self.files.items() for _, s in run_blocks(b) if UNTRUSTED.search(s)]
        self.test(1, "No script injection", not holes, some(holes))

        default, err = api(f"{self.slug}/actions/permissions/workflow")
        bare = [short[p] for p, b in flows.items() if not re.search(r"^permissions:", b, re.M)
                and len(re.findall(r"^    permissions:", b, re.M)) < len(re.findall(r"^    (?:runs-on|uses):", b, re.M))]
        wide = [short[p] for p, b in flows.items() if re.search(r"permissions:\s*write-all", b)]
        if err and bare:
            self.add(2, "Read-only workflow token", UNKNOWN, err)
        else:
            by_default = bool(default) and default["default_workflow_permissions"] == "write"
            bad = wide + (bare if by_default else [])
            self.test(2, "Read-only workflow token", not bad, some(bad) or (f"by repository default only: {some(bare)}" if bare else ""))

        loose = [u for b in self.files.values() for u in USES.findall(b)
                 if not u.startswith("./") and not re.search(r"@[0-9a-f]{40}$|@sha256:", u)]
        self.test(3, "Actions pinned by commit", not loose, f"{len(loose)} uses not pinned: {some(loose)}" if loose else "")
        piped = [short[p] for p, b in self.files.items() if PIPE_SHELL.search(b)]
        self.test(3, "No curl piped to a shell", not piped, some(piped))

    def dependencies(self, temp):
        paths = self.repo.paths
        kinds = {"Cargo.toml": "Cargo.lock", "package.json": "package-lock.json"}
        has = [m for m in (*kinds, "pyproject.toml", "requirements.txt") if m in paths]
        audited = any(AUDIT.search(b) for b in self.files.values())
        if not has:
            for level, name in ((1, "No known vulnerable dependency"), (2, "Dependency updates"), (2, "Dependency audit in CI"), (3, "Lockfile committed")):
                self.add(level, name, NA, "no dependencies")
            return
        self.test(2, "Dependency updates", any(p in paths for p in (".github/dependabot.yml", ".github/dependabot.yaml", "renovate.json", ".github/renovate.json")))
        self.test(2, "Dependency audit in CI", audited)
        missing = [kinds[m] for m in has if m in kinds and kinds[m] not in paths]
        self.test(3, "Lockfile committed", not missing, f"no {some(missing)}" if missing else "")

        found, unread, resolved = [], [], ""
        accepted = {i for p in paths if p in ("deny.toml", ".cargo/audit.toml") for i in ADVISORY.findall(uncommented(show(self.repo, p)))}
        # Each audit runs in an empty folder, away from the repository's own config.
        folder = Path(temp) / f"audit-{self.repo.name}"
        folder.mkdir()
        if "Cargo.toml" in paths:
            if "Cargo.lock" in paths:
                (folder / "Cargo.lock").write_text(show(self.repo, "Cargo.lock"), "utf8")
            elif self.resolve(folder, temp):
                resolved = "no Cargo.lock committed; audited what a fresh build resolves to today"
            data = self.audit(["cargo", "audit", "--db", f"{temp}/advisories", "--no-fetch", "--json", "--file", "Cargo.lock"], folder)
            if data is None or "vulnerabilities" not in data:
                unread.append("cargo audit gave no answer")
            else:
                for row in data["vulnerabilities"]["list"]:
                    name = f"{row['advisory']['id']} {row['package']['name']} {row['package']['version']}"
                    if row["advisory"]["id"] in accepted:
                        self.facts.append(f"Accepted in the repository's config: {name}")
                    else:
                        found.append(name)
                        self.facts.append(f"Vulnerable: {name}, {row['advisory']['title']}; fixed in {some(row['versions']['patched']) or 'no release'}")
                for kind, rows in data.get("warnings", {}).items():
                    names = [f"{r['package']['name']} {r['package']['version']}" for r in rows]
                    self.facts.append(f"Warning, {kind}: {some(names)}")
        if "package-lock.json" in paths:
            if self.visibility != "public":
                unread.append("npm audit not run, the repository is not public")
            else:
                for name in ("package.json", "package-lock.json"):
                    (folder / name).write_text(show(self.repo, name), "utf8")
                data = self.audit(["npm", "audit", "--package-lock-only", "--ignore-scripts", "--json"], folder)
                if data is None or "vulnerabilities" not in data:
                    unread.append("npm audit failed")
                else:
                    for name, row in data["vulnerabilities"].items():
                        found.append(f"npm {name}")
                        self.facts.append(f"Vulnerable: npm {name} {row['range']}, {row['severity']}; fix available: {'yes' if row['fixAvailable'] else 'no'}")
        if "pyproject.toml" in has or "requirements.txt" in has:
            self.facts.append("Python packages were not audited here; Dependabot alerts are the only signal")
        status = FAIL if found else UNKNOWN if unread else PASS
        if status == PASS and not ("Cargo.toml" in paths or "package-lock.json" in paths):
            status, unread = UNKNOWN, ["Python only"]
        if "package.json" in paths and "package-lock.json" not in paths and status == PASS:
            status, unread = UNKNOWN, ["no package-lock.json to audit"]
        self.add(1, "No known vulnerable dependency", status, "; ".join([some(found)] * bool(found) + unread + [resolved] * bool(resolved)))

    def resolve(self, folder, temp):
        """Write a Cargo.lock from a copy of the repository. Cargo builds and runs nothing for this."""
        home = Path(temp) / f"tree-{self.repo.name}"
        copy, todo = home / self.repo.name, [(self.repo.name, self.repo.dir, ref(self.repo))]
        while todo:  # the repository, then any sibling it depends on by path
            name, source, at = todo.pop()
            (home / name).mkdir(parents=True)
            packed = run(["git", "archive", at], cwd=source)
            if packed.returncode or run(["tar", "-x", "-C", str(home / name)], stdin=packed.stdout).returncode:
                return False
            for pin in ("rust-toolchain", "rust-toolchain.toml"):  # do not install a toolchain for this
                (home / name / pin).unlink(missing_ok=True)
            manifest = home / name / "Cargo.toml"
            for other in re.findall(r'path\s*=\s*"\.\./([\w.-]+)"', manifest.read_text("utf8") if manifest.exists() else ""):
                if (PKDOCS.parent / other / ".git").exists() and not (home / other).exists() and other not in [t[0] for t in todo]:
                    todo.append((other, PKDOCS.parent / other, "origin/main"))
        try:
            done = run(["cargo", "generate-lockfile"], cwd=copy, timeout=120)
        except (OSError, subprocess.TimeoutExpired):
            return False
        if done.returncode:
            return False
        (copy / "Cargo.lock").rename(folder / "Cargo.lock")
        return True

    @staticmethod
    def audit(args, folder):
        try:
            return json.loads(run(args, cwd=folder, timeout=90).stdout)
        except (OSError, ValueError, subprocess.TimeoutExpired):
            return None

    def policy(self):
        paths, files = self.repo.paths, self.files
        self.test(2, "Security policy", any(re.fullmatch(r"(\.github/|docs/)?SECURITY\.md", p, re.I) for p in paths))
        if self.visibility != "public":
            self.add(4, "Code scanning", NA, "not public")
        elif not files:
            self.add(4, "Code scanning", NA, "no workflows")
        else:
            self.alerts(4, "Code scanning", "code-scanning", "no analysis found")
        self.test(4, "Code owners", any(p in paths for p in ("CODEOWNERS", ".github/CODEOWNERS", "docs/CODEOWNERS")))
        out = {p: b for p, b in files.items() if PUBLISH.search(b)}
        if not out:
            self.add(4, "Publishing without a stored token", NA, "publishes no package")
        else:
            tokens = [t for b in out.values() for t in STORED_TOKEN.findall(b)]
            oidc = any("id-token: write" in b for b in out.values())
            self.test(4, "Publishing without a stored token", oidc and not tokens,
                      f"stored: {some(tokens)}" if tokens else "" if oidc else "no id-token permission")
        seen = [("publishes a package", bool(out)),
                ("deploys a site", any("deploy-pages" in b or "gh-pages" in b for b in files.values())),
                ("creates GitHub releases", any("gh release create" in b for b in files.values())),
                ("has a Dockerfile", any(re.search(r"(^|/)Dockerfile", p) for p in paths))]
        self.facts.insert(0, f"Exposure: {some([n for n, yes in seen if yes]) or 'none found by the scan'}")

    def level(self):
        """The highest level at which it, and every level below, has all controls. Unknown is not a pass."""
        reached = 0
        for level in range(1, len(LEVELS)):
            if any(r[0] == level and r[2] in (FAIL, UNKNOWN) for r in self.rows):
                break
            reached = level
        return reached

    def report(self):
        at = self.level()
        failed = sum(r[2] == FAIL for r in self.rows)
        unknown = sum(r[2] == UNKNOWN for r in self.rows)
        out = [f"\n## {self.repo.name}", f"- Read at: {self.repo.source}; visibility: {self.visibility or 'UNKNOWN'}",
               f"- Level: {at} {LEVELS[at]}; {failed} failed, {unknown} unknown"]
        tally = []
        for level in range(1, len(LEVELS)):
            counted = [r[2] for r in self.rows if r[0] == level and r[2] != NA]
            tally.append(f"L{level} {counted.count(PASS)}/{len(counted)}")
        out.append(f"- Passed: {', '.join(tally)}")
        out += [f"- {fact}" for fact in self.facts]
        out += [f"- L{level} {status}: {name}{f' ({detail})' if detail else ''}"
                for level, name, status, detail in sorted(self.rows, key=lambda r: r[0]) if status != NA]
        off = [r[1] for r in self.rows if r[2] == NA]
        if off:
            out.append(f"- Not applicable: {', '.join(off)}")
        return "\n".join(out)


def scan(repo, org, temp):
    result = Scan(repo, org)
    if not repo.error:
        try:
            result.read()
            result.github()
            result.workflows()
            result.dependencies(temp)
            result.policy()
        except (RuntimeError, OSError, KeyError, TypeError, subprocess.TimeoutExpired) as err:
            repo.error = f"{type(err).__name__}: {str(err).splitlines()[0] if str(err) else ''}"
    return result


def main():
    args = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    args.add_argument("--only", default="", help="comma-separated repositories")
    args.add_argument("--show", metavar="REPO:PATH", help="print one file as it is on origin")
    args = args.parse_args()
    config = json.loads((ALIGN / "repos.json").read_text("utf8"))
    names = [spec["name"] for spec in config["repos"]]
    wanted, _, path = (args.show or "").partition(":")
    only = {n for n in (wanted or args.only).split(",") if n}
    if only - set(names):
        sys.exit(f"not in repos.json: {', '.join(sorted(only - set(names)))}")
    specs = [spec for spec in config["repos"] if not only or spec["name"] in only]
    org = config["org"]

    with tempfile.TemporaryDirectory(prefix="security-") as temp, ThreadPoolExecutor(8) as pool:
        load = pool.map(lambda spec: Repo(spec, org, temp, False), specs)
        if args.show:
            repo = next(load)
            if repo.error or path not in repo.paths:
                sys.exit(f"{repo.name}: {repo.error or f'no {path} on origin'}")
            print(show(repo, path))
            return
        # One fresh copy of the advisory database, so the audits can run side by side.
        copy = pool.submit(run, ["git", "clone", "-q", "--depth", "1", ADVISORIES, f"{temp}/advisories"])
        repos = list(load)
        copy.result()  # if it failed, each cargo audit fails and reads UNKNOWN
        results = list(pool.map(lambda r: scan(r, org, temp), repos))
        owner, err = api(f"orgs/{org}")
    print("## Organization")
    if err or owner.get("two_factor_requirement_enabled") is None:
        print(f"- UNKNOWN: {err or 'needs an organization owner to read'}")
    else:
        print(f"- Two-factor sign-in required: {'yes' if owner['two_factor_requirement_enabled'] else 'NO'}")
        print(f"- Default member permission: {owner['default_repository_permission']}")
    missing = []
    for result in results:
        if result.repo.error:
            missing.append(result.repo.name)
            print(f"\n## {result.repo.name}\n- NOT READ: {result.repo.error}")
            continue
        if any(r[2] == UNKNOWN for r in result.rows):
            missing.append(result.repo.name)
        print(result.report())
    print(f"\nResult: {'not fully read: ' + ', '.join(missing) if missing else 'complete'}, {len(results)} repositories")
    sys.exit(2 if missing else 0)


if __name__ == "__main__":
    main()
