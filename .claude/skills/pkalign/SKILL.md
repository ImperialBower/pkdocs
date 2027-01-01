---
name: pkalign
description: Check that the documentation of every ImperialBower repository agrees with pkdocs and with the other repositories - EPIC numbers, pointers to pkdocs, links between repositories, old names, closed EPICs, and pkdocs claims that later commits made false. Reads each repository at its up-to-date main on origin, so a stale local checkout does not matter. Use when the user types /pkalign or /pkalign <repo>, or asks "are the repos in alignment", "what is out of date across the repos", or "did that change need a docs update elsewhere".
user-invocable: true
argument-hint: "[repo ...] [--worktree]"
allowed-tools: Bash(python3 .claude/skills/pkalign/align.py*) Read Grep Glob
---

# /pkalign

Reports where the documents of the repositories disagree. It does not fix
anything until the user says so.

The rules it checks against are in `INDEX.md` (where a document lives) and
`reference/epic-numbering.md` (who owns which EPIC numbers). The repositories
it covers are in `.claude/skills/pkalign/repos.json`.

## 1. Run the checker

From the pkdocs root:

```bash
python3 .claude/skills/pkalign/align.py
```

- `/pkalign bowery pkcore` → add `--only bowery,pkcore`.
- To check edits before they are committed, add `--worktree`. A checkout that
  is behind, or on another branch, is still read from origin.

It fetches each repository and reads `origin`'s default branch. **Never pull,
switch branch or stash to get a current copy**: the checkout may hold the
user's work, and the checker does not need it. A repository with no checkout is
read from a temporary clone.

Exit 0 is aligned, 1 is misaligned, 2 means a repository could not be checked.
If any row says `NOT CHECKED`, say so first. Never call the result aligned
when it is incomplete.

## 2. Judge what a script cannot

The "To judge" list says where to look, not what is wrong. Commits since a
document was read do not make it false.

1. **Drift.** For each pkdocs document whose State is Current or Planned, see
   what changed in the repository since the commit it cites
   (`git -C ../<repo> log --oneline <commit>..origin/main`). If a change touches
   something the document claims, check that claim against
   `git -C ../<repo> show origin/main:<path>`. Read files that way, not from
   disk, because the checkout may be behind. Skip documents marked Superseded.
2. **State.** Does each `State` line, and its row in `INDEX.md`, still hold? Is
   work described as planned already done?
3. **Place.** Is there a document in the wrong repository by the rule in
   `INDEX.md`? A new document in a repository that several repositories can make
   false belongs here.
4. **Possible old registry references.** Decide whether each is an instruction
   (fix it) or a record of what was done (leave it).

Do not report history as misaligned: changelogs, audits, closed EPICs, and
documents that cite the commit they read.

## 3. Report

- First line: aligned, not aligned, or incomplete.
- Then what is wrong, by repository, with `path:line` and the fix. Put a wrong
  instruction above a dead link, and a dead link above stale text.
- Then what only the user can decide.
- Mention a checkout that is behind or has uncommitted work only if it affects a
  fix: that repository must be pulled before it is edited.

End by offering to make the fixes.

## 4. Fix, if asked

- Edit only a checkout that is on its default branch and not behind. If it is
  not, ask the user to update it first.
- Follow that repository's own `CLAUDE.md`: a changelog line, an `.okf/log.md`
  entry, a validator.
- Leave everything uncommitted. The user commits and pushes. If a fix links to
  a new pkdocs page, tell them to push pkdocs first.
- Run the checker again with `--worktree`, then give the commit commands.

## Keeping it current

Edit `repos.json` when:

| Change | Edit |
|---|---|
| A repository joins the family | Add it to `repos`. `epics` is `shared` if it takes numbers from pkdocs, `own` if it numbers its own run. `own_through: N` if it is `shared` but its EPICs up to N are an older run of its own. `"pointer": false` if it need not mention pkdocs |
| A repository is planned, then created | Put it in `planned`; the checker reports the day it exists |
| A repository is renamed | Add old and new to `renamed` |
| Two repositories must keep one number | Record why in `epic-numbering.md`, then add it to `known_overlaps` |

Never add an overlap only to make the check pass.
