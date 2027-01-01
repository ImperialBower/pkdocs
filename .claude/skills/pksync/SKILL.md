---
name: pksync
description: Update the local checkout of every ImperialBower repository and list the status of each. A checkout on its default branch (main) is pulled, fast-forward only; one on another branch is left alone and its branch is named. Use when the user types /pksync or /pksync <repo>, or asks "pull all the repos", "are my checkouts up to date", or "which branch is each repo on".
user-invocable: true
argument-hint: "[repo ...] [--check]"
allowed-tools: Bash(python3 .claude/skills/pksync/sync.py*)
---

# /pksync

From the pkdocs root:

```bash
python3 .claude/skills/pksync/sync.py
```

- `/pksync bowery pkcore` → add `--only bowery,pkcore`.
- `/pksync --check`, or a question about status only → add `--check`. It pulls
  nothing.

The repositories are those in `.claude/skills/pkalign/repos.json`.

Reply with the script's bulleted list as printed, and nothing else. If a line
says `NOT UPDATED` or `NOT READ`, add one sentence after the list on what the
user can do about it. Do not fix it yourself: never switch branch, stash,
merge, rebase, reset or push.
