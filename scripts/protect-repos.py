#!/usr/bin/env python3
"""Protect `main`, the release tags and the publishing environments.

    protect-repos.py                  preview the repositories that publish or deploy
    protect-repos.py --all            preview the other public ones too
    protect-repos.py --only a,b       preview these only
    protect-repos.py ... --apply      make the changes

A preview changes nothing. Needs `gh`, signed in as an admin.

What it sets, in each repository:
  "Protect main"          no deletion, no force push, a pull request with no
                          approval needed, and the CI checks listed below
  "Protect release tags"  a v* tag can be made, but not moved or deleted
  npm / pypi environment  you approve each release, and only from a v* tag

Running it again is safe. It brings its own two rulesets back to what is
written here, so make lasting changes in this file and not on GitHub. It leaves
other rulesets alone, and any environment that already has reviewers.

To undo: Settings > Rules > Rulesets, delete the two; Settings > Environments.

Exit: 0 fine, 1 something was refused or could not be read.
"""
import argparse
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ORG = "ImperialBower"
ACTIONS = 15368  # the GitHub Actions app: no other app can report these checks

# The checks to require. Only ones that run on every pull request, under a name
# that stays the same. Left out on purpose: names with a Rust version in them,
# beta and nightly, and jobs that run for some paths only. A required check that
# never runs blocks every merge.
FIRST = {
    "bowery": ["Browser build", "Browser proof", "Clippy", "Deny", "Doc", "Fmt", "Rust stable", "Wasm"],
    "pkcore.js": ["Build and test"],
    "pkcore.py": ["test"],
    "pkarena0-web": ["test"],
    "pkgto-web": [],  # has no CI on pull requests
    "pktoy-kuhn": ["test"],
    "pktoy-leduc": ["playwright", "rust"],
}
REST = {
    "pkdocs": [],  # has no CI
    "pkdealer": ["Clippy", "Documentation", "Format", "Test (Rust stable)", "Workspace Structure Check"],
    "bower": ["build & test", "clippy & purity", "docs", "fmt", "security-scan"],
    "cardpack.rs": ["Clippy", "Doc", "Fmt", "Rust stable", "WASM Build", "no_std host build"],
    "pkmental": ["Fmt"],  # its other checks failed on its only pull request
    "pkkuhn-mental": ["Clippy", "Deny", "Doc", "Fmt", "Rust stable"],
    "pktui": ["Clippy", "Deny", "Doc", "Fmt", "Rust stable"],
    "pknotebook": ["docker-build", "test"],
    "ckc-rs": ["Clippy", "Fmt", "Rust stable"],
}
# Not here: pkcore has a ruleset of its own, and pkspectator is private, where
# rulesets need a paid plan.

# The names are part of the trusted-publisher setup. Do not rename them.
ENVIRONMENTS = {"pkcore.js": "npm", "pkcore.py": "pypi"}


class Refused(Exception):
    pass


def api(path, method="GET", body=None, missing_ok=False):
    args = ["gh", "api", "-X", method, path] + (["--input", "-"] if body is not None else [])
    done = subprocess.run(args, input=json.dumps(body) if body is not None else None,
                          capture_output=True, text=True, timeout=60)
    if done.returncode:
        if missing_ok and "HTTP 404" in done.stderr:
            return None
        raise Refused(f"{method} {path}: {done.stderr.strip() or done.stdout.strip()}")
    return json.loads(done.stdout) if done.stdout.strip() else None


def main_ruleset(checks):
    rules = [
        {"type": "deletion"},
        {"type": "non_fast_forward"},
        {"type": "pull_request", "parameters": {
            "required_approving_review_count": 0,
            "dismiss_stale_reviews_on_push": False,
            "require_code_owner_review": False,
            "require_last_push_approval": False,
            "required_review_thread_resolution": False}},
    ]
    if checks:
        rules.append({"type": "required_status_checks", "parameters": {
            "strict_required_status_checks_policy": False,
            "required_status_checks": [{"context": c, "integration_id": ACTIONS} for c in checks]}})
    return {"name": "Protect main", "target": "branch", "enforcement": "active", "bypass_actors": [],
            "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}}, "rules": rules}


def tag_ruleset():
    return {"name": "Protect release tags", "target": "tag", "enforcement": "active", "bypass_actors": [],
            "conditions": {"ref_name": {"include": ["refs/tags/v*"], "exclude": []}},
            "rules": [{"type": "deletion"}, {"type": "update"}]}


def same(want, have):
    """Does what GitHub has contain all we want? It adds fields of its own."""
    if isinstance(want, dict):
        return isinstance(have, dict) and all(k in have and same(v, have[k]) for k, v in want.items())
    if isinstance(want, list):
        return isinstance(have, list) and len(want) == len(have) and all(any(same(w, h) for h in have) for w in want)
    return want == have


def conclusions(slug, commit):
    """Each check's results on a commit."""
    found = {}
    for run in api(f"{slug}/commits/{commit}/check-runs?per_page=100")["check_runs"]:
        found.setdefault(run["name"], set()).add(run["conclusion"])
    return found


def plan(name, checks, me):
    """(notes, steps). A step is (what it does, method, path, body)."""
    slug, notes, steps = f"repos/{ORG}/{name}", [], []
    repo = api(slug)
    if not repo["permissions"]["admin"]:
        raise Refused("you are not an admin of this repository")

    if checks:
        pulls = api(f"{slug}/pulls?state=all&base={repo['default_branch']}&sort=created&direction=desc&per_page=1")
        ran = conclusions(slug, pulls[0]["head"]["sha"]) if pulls else {}
        for check in [c for c in checks if c not in ran]:
            notes.append(f"NOT required: `{check}` did not run on the latest pull request; correct its name in this file")
        checks = [c for c in checks if c in ran]
        tip = conclusions(slug, repo["default_branch"])
        for check in [c for c in checks if tip.get(c, set()) & {"failure", "timed_out"}]:
            notes.append(f"`{check}` fails on {repo['default_branch']} now; fix it, or nothing can be merged")
    if not checks:
        notes.append("no CI check will be required")

    current = {r["name"]: r["id"] for r in api(f"{slug}/rulesets?includes_parents=false&per_page=100")}
    for want, what in ((main_ruleset(checks), f"pull request, no force push, checks: {', '.join(checks) or 'none'}"),
                       (tag_ruleset(), "v* tags cannot be moved or deleted")):
        found = current.get(want["name"])
        if not found:
            steps.append((f"create \"{want['name']}\": {what}", "POST", f"{slug}/rulesets", want))
        elif not same(want, api(f"{slug}/rulesets/{found}")):
            steps.append((f"reset \"{want['name']}\" to: {what}", "PUT", f"{slug}/rulesets/{found}", want))
        else:
            notes.append(f"\"{want['name']}\" is already in place")

    label = ENVIRONMENTS.get(name)
    if label:
        path = f"{slug}/environments/{label}"
        have = api(path, missing_ok=True)
        if have is None:
            raise Refused(f"there is no environment `{label}`; is the publish workflow still using it?")
        policies, reviewed = [], any(r["type"] == "required_reviewers" for r in have["protection_rules"])
        custom = (have.get("deployment_branch_policy") or {}).get("custom_branch_policies")
        if custom:
            policies = [(p["name"], p.get("type", "branch")) for p in api(f"{path}/deployment-branch-policies")["branch_policies"]]
        if reviewed:
            notes.append(f"environment `{label}` already has reviewers; left alone")
        else:
            waits = [r["wait_timer"] for r in have["protection_rules"] if r["type"] == "wait_timer"]
            # The tag rule goes second: GitHub accepts it only once this is on.
            steps.append((f"environment `{label}`: {me['login']} approves each release", "PUT", path, {
                "wait_timer": waits[0] if waits else 0, "prevent_self_review": False,
                "reviewers": [{"type": "User", "id": me["id"]}],
                "deployment_branch_policy": {"protected_branches": False, "custom_branch_policies": True}}))
        if ("v*", "tag") not in policies and (custom or not reviewed):
            steps.append((f"environment `{label}`: only from v* tags", "POST", f"{path}/deployment-branch-policies",
                          {"name": "v*", "type": "tag"}))
    return notes, steps


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    which = parser.add_mutually_exclusive_group()
    which.add_argument("--all", action="store_true", help="every repository in this file")
    which.add_argument("--only", default="", help="comma-separated repositories")
    parser.add_argument("--apply", action="store_true", help="make the changes")
    args = parser.parse_args()
    known = {**FIRST, **REST}
    names = [n for n in args.only.split(",") if n] or list(known if args.all else FIRST)
    if set(names) - set(known):
        parser.error("not in this file: " + ", ".join(sorted(set(names) - set(known))))

    try:
        me = api("user")
    except Refused as err:
        sys.exit(str(err))

    def attempt(name):
        try:
            return plan(name, known[name], me)
        except (Refused, KeyError, TypeError, ValueError, subprocess.TimeoutExpired) as err:
            return err

    with ThreadPoolExecutor(6) as pool:
        plans = list(pool.map(attempt, names))
    bad = changes = 0
    for name, found in zip(names, plans):
        print(f"\n{name}")
        if isinstance(found, Exception):
            bad += 1
            print(f"  SKIPPED: {found}")
            continue
        notes, steps = found
        for note in notes:
            print(f"  note: {note}")
        for what, method, path, body in steps:
            if args.apply:
                try:
                    api(path, method, body)
                except (Refused, subprocess.TimeoutExpired) as err:
                    bad += 1
                    print(f"  FAILED: {what}\n    {err}")
                    break  # the next step may depend on this one
            changes += 1
            print(f"  {'done' if args.apply else 'would'}: {what}")
    print(f"\n{changes} {'changes made' if args.apply else 'changes to make; nothing was changed. Add --apply to make them'}")
    if bad:
        print(f"{bad} not done, see above")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
