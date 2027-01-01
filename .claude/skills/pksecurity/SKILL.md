---
name: pksecurity
description: Write a security report for the whole ImperialBower family - a level from 0 to 4 for each repository pkdocs covers, the evidence behind it, and ranked recommendations for hardening. Covers GitHub settings, branch protection, workflows, dependencies, secrets and publishing. Use when the user types /pksecurity, /pksecurity <repo ...>, or asks "how secure are the repos", "which repos need hardening", "what should I lock down first", or "did our security get better". Not a code review of a diff - that is /security-review.
user-invocable: true
argument-hint: "[repo ...]"
allowed-tools: Bash(python3 .claude/skills/pksecurity/scan.py*) Read Grep Glob
---

# /pksecurity

| Invocation | Does | Writes |
|---|---|---|
| `/pksecurity` | Every repository in `.claude/skills/pkalign/repos.json` | `SECURITY_REPORT_<YYYY-MM-DD>.md` in pkdocs, ignored by git |
| `/pksecurity bowery pkcore` | Those only, in the reply | Nothing |

**The report stays local.** pkdocs is public and the report lists holes that
are still open. Never stage it, copy it into a tracked file, publish it or open
issues from it, unless the user asks for that after being told it is public.

**Change nothing.** No setting, no other repository, no pull request. The
recommendations say how; the user decides.

## 1. Run the scan

From the pkdocs root:

```bash
python3 .claude/skills/pksecurity/scan.py
```

- For some repositories only, add `--only bowery,pkcore`.
- To read a file as it is on origin: `--show pkcore:.github/workflows/ci.yml`.
  Not from disk: the checkout may be behind.

Exit 2 means something was not read. Say what, and never count it as a pass.

## 2. The levels

A repository is at a level when it passes every control of that level and of
those below. "Not applicable" does not count against it; `UNKNOWN` does.

| Level | Means | Controls |
|---|---|---|
| 0 Open | A basic control is missing | |
| 1 Basic | Known problems get noticed | Dependabot alerts, secret scanning, no known vulnerable dependency, no unsafe workflow trigger, no script injection |
| 2 Guarded | Mistakes are stopped | Push protection, no force push, pull request required, private vulnerability reports, security policy, read-only workflow token, dependency updates, dependency audit in CI |
| 3 Hardened | The supply chain is fixed in place | Status checks required, actions pinned by commit, no curl piped to a shell, lockfile committed |
| 4 Verified | Others can check it | Code scanning clean, code owners, publishing without a stored token |

Take the level from the scan; never adjust it. Most repositories bunch at the
bottom because one missing control holds them there, so always show the
`Passed` counts beside it. A level measures controls, not whether the code is
safe. Say so in the report.

## 3. Check before you recommend

The scan matches text. Look at the source, with `--show`, for:

- **Unsafe trigger or script injection:** always. Say who can reach it and what
  they would get, or say it is a false alarm.
- **A vulnerable dependency:** does this repository use the affected part, on
  input that others control? An advisory in a dev-dependency or in a site that
  runs in the visitor's own browser matters less than one in a server.
- **Lockfile:** a library may leave it out by choice. Look for a stated reason
  before recommending one. Applications, sites and published bindings should
  commit it.
- **Exposure:** the scan sees publishing, sites, releases and Dockerfiles. For a
  repository with a server or a Dockerfile, read enough to say what listens,
  as which user, and whether it has authentication.
- **Dependabot says "none open" but the audit found something:** the two use
  different databases. Trust the finding.
- **"Accepted in the repository's config":** the owner decided. List it, and do
  not recommend against it unless its stated reason no longer holds.
- **A single maintainer:** a required approval or code-owner review can lock
  them out of their own repository. Recommend a required pull request with
  status checks and no approvals, unless there are other maintainers.

## 4. Rank

By what an attacker gains, then by effort:

1. Anything exploitable now, and any leaked secret. A leaked secret is revoked
   first and cleaned from history second.
2. What reaches other people: repositories that publish a package or deploy a
   site come before those that do neither. A stored publish token is the worst
   of these.
3. Known vulnerable dependencies that are reachable.
4. One setting that fixes many repositories, such as an organization default.
5. The rest, smallest first.

Put the same gap in several repositories in one recommendation that names them
all. Where one repository already does it well, point at its file as the model.

Each recommendation has the repositories, the risk in one sentence, the exact
setting, command or file change, the effort, and what could break. Leave out
any that you cannot tie to a line of the scan or to a file you read. Check a
GitHub setting's name in the current documentation if you are not sure of it,
and say so when it needs a paid plan.

## 5. Write `SECURITY_REPORT_<YYYY-MM-DD>.md`

Only for a full scan. The date is today's, as in `SECURITY_REPORT_2026-12-27.md`.
First read the newest earlier report, if there is one, to say what changed, and
name it under "Since the last report". Keep the earlier reports. A second run on
the same day replaces that day's file; compare with the one it replaces.

```markdown
# Security of the ImperialBower repositories

> Written by `/pksecurity` on <date>. **Local only: do not commit.** Levels
> measure the controls around the code, not the code itself.

## Summary
<!-- Three to five sentences: the state, the worst thing, the first step. -->

## Levels
| Repository | Commit | Level | L1 | L2 | L3 | L4 | Exposure | Held back by |
|---|---|---|---|---|---|---|---|---|
| pkcore | `06b12a10` | 1 Basic | 5/5 | 7/8 | 3/4 | 2/3 | Package, releases | Push protection |

## Do first
<!-- At most 10, ranked, each as in step 4. -->

## Organization
<!-- Two-factor sign-in, default permission. -->

## By repository
### <repo>
<!-- What it exposes, what it does well, its open gaps, what was accepted. -->

## Not checked
<!-- Every UNKNOWN and why. Then what this scan never covers: the code's own
     logic, git history for old secrets, and Python packages. -->

## Since the last report
<!-- Levels that moved, findings fixed, findings new. Leave out the first time. -->
```

## 6. Report

Short: what could not be read, how many repositories are at each level, the
first three recommendations and why, what changed, and the path of the report.
