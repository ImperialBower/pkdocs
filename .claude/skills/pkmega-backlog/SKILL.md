---
name: pkmega-backlog
description: Build one backlog for the whole ImperialBower family - the open EPICs, bugs, tech debt, GitHub issues, pull requests, unreleased changes and stale version pins of every repository pkdocs covers - with the work that crosses repositories in the order it has to happen. Adds to the global /backlog, which covers one repository. Use when the user types /pkmega-backlog, /pkmega-backlog <repo ...> or /pkmega-backlog next [n], or asks "what is open across the repos", "what should I work on next across everything", or "which repos are waiting on a release".
user-invocable: true
argument-hint: "[repo ...] | next [n]"
allowed-tools: Bash(python3 .claude/skills/pkmega-backlog/survey.py*) Read Grep Glob
---

# /pkmega-backlog

One backlog over every repository in `.claude/skills/pkalign/repos.json`. Each
repository's own backlog stays the authority on its items. This one says what
is open where, what waits on what, and what to do first. It links; it does not
copy.

| Invocation | Does | Writes |
|---|---|---|
| `/pkmega-backlog` | Full survey | `BACKLOG.md` in pkdocs |
| `/pkmega-backlog bowery pkcore` | Survey of those only, in the reply | Nothing |
| `/pkmega-backlog next [n]` | The next `n` items across all of them, default 3 | Nothing |

For the categories, the goal-file rules and the 🤖 marker, follow the global
`/backlog` skill (`~/.claude/skills/backlog/SKILL.md`). Do not follow its steps
that create or update `docs/TECHNICAL_DEBT.md`, or that run a code review.
**Edit no other repository.** If one has no backlog or a stale one, suggest
running `/backlog` there.

## 1. Run the survey

From the pkdocs root:

```bash
python3 .claude/skills/pkmega-backlog/survey.py
```

- For some repositories only, add `--only bowery,pkcore`.
- To read a file as it is on origin: `--show pkcore:docs/BACKLOG.md`. Do not
  read it from disk, and never pull or switch a branch: the checkout may be
  behind, or hold the user's work.
- To list a repository's code markers: `--markers pkcore`.

Exit 2 means a repository or its GitHub data was not read. Say which one first,
and never call that backlog complete.

## 2. Decide what is open

The survey reports facts, not a backlog.

1. **Read each repository's Backlog and Goal file** with `--show`. Where there
   is a backlog, its order and wording win. Where there is none, use the
   survey's lines.
2. **Check what may be stale.** "N commits since" says where to look, not what
   is wrong. Check each item you plan to rank high against its source, or
   against `git -C ../<repo> log --oneline <commit>..origin/HEAD`. Drop
   finished work.
3. **Judge the EPIC lines.** "No status given" is not "open": many are early
   notes or reference pages. List one only if its repository's backlog or
   roadmap says work is left. A table with one row open is often finished work
   with a stale row; look before you call it in progress.
4. **Tech debt and markers:** give the count and a link for each repository.
   Bring over only bugs and items that block something.
5. **Dependency-bot pull requests:** one line per repository, with the count.

## 3. Join what crosses repositories

This is the part no single backlog has.

- **Same work, several places.** One EPIC tracked in two repositories, or an
  item in one that is "waiting for" another, is one item that names them all.
  Match by the work, not by the number: `reference/epic-numbering.md` lists
  numbers that two repositories use for different EPICs.
- **Version pins.** Compare each `Pin:` with that package's `Version:`. For
  Rust, `"0.25.1"` accepts any 0.25.x but not 0.26. Put the bumps in dependency
  order: a library that others use is bumped and released before them. A
  version on `main` may not be published; check before you tell the user to
  pin it.
- **Blockers.** For an item that another repository waits on, name who waits.
- **Planned repositories.** Work that needs one starts with creating it.

## 4. Rank

First rule first; within a rule, the smaller item first:

1. The next deliverable of a goal that is not yet met. A goal whose
   deliverables are all `shown` orders and parks nothing.
2. Bugs with a wrong result for users.
3. Work already started.
4. Work that another repository waits on, most waiting first.
5. Planned EPICs, in their repository's own order.
6. Refactors and tech debt.
7. 🤖 items, unless a repository's own backlog ranks them higher.

A goal ranks and parks only its own repository's items.

## 5. Write `BACKLOG.md`

Only for a full survey. Read the current file first and keep anything the user
wrote by hand.

**pkdocs is public. Never write an item from a repository the survey marks
PRIVATE or VISIBILITY UNKNOWN.** Report those in the reply only. The same goes
for what `INDEX.md` marks "Name only".

```markdown
# Backlog of the ImperialBower repositories

> Written by `/pkmega-backlog` on <date>. Each repository's own backlog is the
> authority on its items. 🤖 marks a machine suggestion.

## Do next
<!-- At most 10, ranked. -->
1. **<title>** (<repo>) — <why now>. [<source>](<link>)

## Across repositories
<!-- Release and pin order, shared EPICs, who waits on whom. -->

## By repository
### <repo>
<!-- Open items, one line each. Then: debt count and link, bot pull requests. -->

## Read at
| Repository | Commit | Own backlog |
|---|---|---|
| pkcore | `3a9f26b6` | [2026-12-26](<link>) |
```

- Link with full `https://github.com/ImperialBower/<repo>/blob/main/<path>`
  URLs. `/pkalign` checks those, so a moved EPIC shows up as a dead link.
- Keep the first two columns of **Read at** in that form. The next survey reads
  them to say which repositories have not moved since.
- Leave out a repository with nothing open, except in **Read at**.
- If the last file is incomplete because a repository was not read, say so at
  the top of it.

## 6. Report

Short: what could not be read, the first three items and why, what changed
since the last `BACKLOG.md`, and which repositories need their own `/backlog`
run. Private items go here. End by asking what to start.

For `next [n]`, do steps 1 to 4 and give only the ranked items, each with its
repository, source, why now, and first step.

Leave everything uncommitted. The user commits and pushes.
