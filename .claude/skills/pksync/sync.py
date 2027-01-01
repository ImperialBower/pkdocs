#!/usr/bin/env python3
"""Bring every ImperialBower checkout that is on its default branch up to date.

Uses /pkalign's repository list. It fetches each checkout beside pkdocs, and
fast-forwards those on the default branch. That is all it changes: it never
switches branch, stashes, rebases, makes a merge commit, or pushes.

    sync.py              update, then print one bullet for each repository
    sync.py --check      report only; fetch, but update no checkout
    sync.py --only a,b   these repositories only

Exit: 0 every checkout was read and none failed to update, 1 otherwise.
"""
import argparse
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ALIGN = Path(__file__).resolve().parent.parent / "pkalign"
sys.dont_write_bytecode = True
sys.path.insert(0, str(ALIGN))
from align import PKDOCS, git, text  # noqa: E402


def commits(n):
    return f"{n} commit{'' if n == 1 else 's'}"


def sync(name, org, check):
    """Return (ok, status) for one repository."""
    path = PKDOCS if name == "pkdocs" else PKDOCS.parent / name
    if not (path / ".git").exists():
        return True, "no local checkout"
    here = text(path, "branch", "--show-current")
    where = f"on branch `{here}`" if here else "on no branch (detached HEAD)"
    dirty = len(text(path, "status", "--porcelain").splitlines())
    tail = f"; {dirty} uncommitted file{'' if dirty == 1 else 's'}" if dirty else ""
    try:
        remote = text(path, "remote", "get-url", "origin")
        if not re.search(rf"[/:]{re.escape(org)}/{re.escape(name)}(\.git)?/?$", remote, re.I):
            return False, f"{where}; NOT UPDATED: origin is another repository{tail}"
        git(path, "fetch", "-q", "origin")
        found = re.search(r"refs/heads/(\S+)\s+HEAD", text(path, "ls-remote", "--symref", "origin", "HEAD"))
        if not found:
            return False, f"{where}; NOT UPDATED: origin has no default branch{tail}"
        main = found.group(1)
        if here != main:
            return True, f"{where}{tail}"
        ref = f"refs/remotes/origin/{main}"
        ahead, behind = map(int, text(path, "rev-list", "--left-right", "--count", f"HEAD...{ref}").split())
        if ahead and behind:
            return False, f"on `{main}`; NOT UPDATED: {commits(ahead)} not pushed and {commits(behind)} behind{tail}"
        if ahead:
            return True, f"on `{main}`, up to date; {commits(ahead)} not pushed{tail}"
        if not behind:
            return True, f"on `{main}`, up to date{tail}"
        if check:
            return True, f"on `{main}`, {commits(behind)} behind{tail}"
        # The fetch is done, so this is the rest of `git pull --ff-only`. Git
        # refuses, and changes nothing, if it would overwrite uncommitted work.
        git(path, "merge", "-q", "--ff-only", "--no-autostash", ref)
        return True, f"on `{main}`, pulled {commits(behind)}{tail}"
    except (RuntimeError, OSError, subprocess.TimeoutExpired) as err:
        return False, f"{where}; NOT UPDATED: {str(err).splitlines()[0]}{tail}"


def attempt(name, org, check):
    try:
        return sync(name, org, check)
    except (RuntimeError, OSError, subprocess.TimeoutExpired) as err:
        return False, f"NOT READ: {str(err).splitlines()[0]}"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="report only, update no checkout")
    parser.add_argument("--only", default="", help="comma-separated repository names")
    args = parser.parse_args()
    config = json.loads((ALIGN / "repos.json").read_text("utf8"))
    names = [r["name"] for r in config["repos"]]
    only = [n for n in args.only.split(",") if n]
    unknown = sorted(set(only) - set(names))
    if unknown:
        parser.error("not in repos.json: " + ", ".join(unknown))
    names = [n for n in names if not only or n in only]
    with ThreadPoolExecutor(8) as pool:
        results = list(pool.map(lambda n: attempt(n, config["org"], args.check), names))
    for name, (_, status) in zip(names, results):
        print(f"- **{name}**: {status}")
    return 0 if all(ok for ok, _ in results) else 1


if __name__ == "__main__":
    sys.exit(main())
