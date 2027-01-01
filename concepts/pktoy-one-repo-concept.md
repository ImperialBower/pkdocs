# One pktoy repository

- **Written:** 28 December 2026 (concept 0.1)
- **Read against:** pktoy-cycle `f9faf86` (0.1.0), pktoy-kuhn `ca18251` (0.4.1), pktoy-leduc `cf603e2` (0.3.0), pkcore `29798db0`, bower `b8f1c5d`, bowery `336d618`
- **State:** Current. Approved and built 28 December 2026: `pktoy` 0.7.0 holds the three games, and the old addresses redirect. The style and the page code are shared since 0.7.2 (§ 9, step 7). All three old repositories are archived, and their redirects still work (checked 31 December 2026). Nothing is left

**The three toy-game pages move into one repository, `pktoy`, with one site.**

pktoy-cycle was read on GitHub. The other repositories were read from local
checkouts at the commits above. Nothing was built or run for this document.

It replaces one decision of
[`theory-book-concept.md`](theory-book-concept.md) § 0: "a page per toy game,
each in its own repository". The rest of that document stays.

---

## 1. Why

The three pages have one goal: to show the math behind poker solvers, and to
let a reader move it. One goal is one product. Today it is three repositories,
and two more are planned (`pktoy-clairvoyance`, and possibly `pktoy-piles`).

On 25 December 2026 two things were chosen to keep the repositories the same:
the playbook stack and the bowery views. Three days later this is the state:

| Fact | pktoy-cycle | pktoy-kuhn | pktoy-leduc |
|---|---|---|---|
| On the `rust-page` stack | Yes | No | No |
| `make ayce` | Yes | No | Yes, but its own |
| Lint in the Makefile | fmt, clippy pedantic, `cargo deny`, rayon check | None | fmt, clippy, rayon check |
| Rust version pinned | Yes | No (`stable`) | Yes |
| `wasm-pack` in CI | 0.15.2 | 0.13.1 | 0.13.1 |
| Actions pinned by hash | No | No | Yes |
| Security scan | Yes | No | No |
| pkcore pin | 0.27.1 | 0.27.0 | 0.27.0 |
| Style | `www/style.css` | `www/math.css`, and styles in `index.html` | The same as Kuhn |

The pages also copy from each other:

- `math.css` is 212 lines in Kuhn and 214 in Leduc. 50 lines differ.
- `math.js` is 808 lines in Kuhn and 765 in Leduc. About 173 lines are the same.
- Each of the three has its own `AppInfo::version`, its own page footer, and
  its own code that draws cards and bars.

A reader also gets three sites with three addresses. Nothing puts the lessons
in an order.

## 2. Goals

1. One repository, `pktoy`. One Makefile, one CI, one pkcore pin, one version.
2. One site, with a front page that puts the games in an order: the cycle,
   then Kuhn, then Leduc.
3. Shared page code is written once.
4. A new game is a new folder.
5. Every lesson and every game works as it does today. The browser tests
   that pass today prove it.

## 3. Not goals

- No change to what a lesson says or does.
- No rewrite of a page. A page moves first. Shared code comes out after.
- Not the book (stage 2 of the theory-book concept).
- Kuhn and Leduc, the games, stay in pkcore.
- pkgto-web and pkarena0-web stay where they are.

## 4. What must not happen

- A page loads the wasm file of a different game.
- A browser test is lost in the move.
- A live address shows 404 with no redirect.
- A page is down for a time between the old site and the new one.

## 5. The ways that were weighed

| Way | What it is | Why, or why not |
|---|---|---|
| **A. One repository, one crate for each game** | A Cargo workspace. Each game builds its own wasm file | **Chosen, 28 December 2026.** It ends the drift, and each page loads only what it needs |
| B. Keep the repositories, add a front-page repository | A small `pktoy` repository that links to the three sites | No address moves. But the drift stays, and each new game adds a repository, a CI and a pkcore pin |
| C. One repository, one crate | One wasm file for all the games | Every page loads every game. One game's dependency (Leduc's worker, the cycle's `serde`) becomes every page's |

## 6. The design

### The layout

```
pktoy/
  Cargo.toml                 the workspace: members, one version, one pkcore pin, the lints
  games/
    cycle/  Cargo.toml  src/     crate pktoy-cycle
    kuhn/   Cargo.toml  src/     crate pktoy-kuhn
    leduc/  Cargo.toml  src/     crate pktoy-leduc
  www/
    index.html               the front page
    shared/                  style and page code that more than one game uses
    cycle/  index.html  math.html  ...  pkg/
    kuhn/   index.html  math.html  ...  pkg/
    leduc/  index.html  math.html  worker.js  ...  pkg/
  tests/
    cycle/  kuhn/  leduc/    the Playwright specs, as they are today
  docs/                      every EPIC of the three repositories
  Makefile  .github/  ...    from the rust-page stack
```

The crates keep their names. So the wasm files keep their names
(`pktoy_kuhn.js`), and the imports in the pages do not change.

### The site

| Today | After |
|---|---|
| `imperialbower.github.io/pktoy-cycle/` | `imperialbower.github.io/pktoy/cycle/` |
| `imperialbower.github.io/pktoy-kuhn/` | `imperialbower.github.io/pktoy/kuhn/` |
| `imperialbower.github.io/pktoy-leduc/` | `imperialbower.github.io/pktoy/leduc/` |
| None | `imperialbower.github.io/pktoy/`, the front page |

`math.html` keeps its file name in each folder.

The browser keeps saved data for each site host, not for each path. All the
addresses are on `imperialbower.github.io`. So Leduc's saved training and its
`pktoy-leduc:rules-seen` key are still there after the move.

### The build

- `make build` runs `wasm-pack` once for each crate, into `www/<game>/pkg`.
- `make test` runs the Rust tests of the workspace, then Playwright. There is
  one Playwright project for each game and one server on `www/`. Leduc keeps
  its `page`, `embedded`, `math` and `contract` projects.
- Leduc's test-count guard becomes a guard for every game. Today it expects
  48, 48, 66 and 2 tests. A lost test fails the build.
- `make lint` is pktoy-cycle's: fmt, clippy at pedantic, `cargo deny`, and the
  rayon check for each crate.
- One Pages workflow builds, tests and deploys `www/`.
- One version for the whole workspace, shown in every page footer.

### The teaching games

The decision of 27 December 2026 stays: a game that only teaches starts with
its page. `games/cycle/src/cycle.rs` stays a module with no page code in it.

One thing gets easier. That decision ruled out a shared games library because
it added a release step. In a workspace, a second page can use the cycle by
path, with no release.

### The old repositories

1. The last commit of each old repository replaces its pages with a redirect
   page for each old address.
2. Its README points to `pktoy`.
3. It is then archived on GitHub.

To check before step 3: an archived repository still serves its Pages site.
If it does not, the old repositories stay open and get no more work.

### EPIC numbers

- `pktoy` takes the two blocks that are in use: 160 to 169 and 170 to 179.
- EPIC-160 and EPIC-170 keep their numbers and move to `pktoy/docs/`.
- Kuhn's `EPIC-WEB-01` to `05` move as they are. They are a record.
- The next new EPIC in `pktoy` is EPIC-161.

## 7. What it touches outside

| Where | What |
|---|---|
| pkcore `.claude/skills/audit-release/SKILL.md:34-35`, `:68`, `:108`, `:227-228` | Finds the page repositories by name. If it is not changed, it stops auditing them and does not say so |
| pkcore `ROADMAP.md:29-30`, `.okf/ecosystem/downstream-repos.md:20-21`, `.huxley:13` | The lists of downstream repositories |
| pkcore `docs/epics/GOALS.md:25`, `:38` | D-7 checks for the two play links in the README. They change |
| pkcore `docs/BACKLOG.md`, EPIC-141 (`:253`, `:439`, `:631`) | Names and one `path:line` in pktoy-cycle |
| pkcore `.github/workflows/basic.yaml:225` | A comment |
| bower `docs/EPIC-31_Lab_Specs.md` | The lab specs. The Leduc half is built in pktoy-leduc. The Kuhn half is open. Phase 5 runs the specs from a different repository, so its paths change |
| bower `books/rust4failures/src/prelude/ch00c-why_rust.md:96` | A link to the Kuhn page, in a book |
| bowery `docs/EPIC-111_Views.md` | Names its first users |
| folkengine/.claude, the `rust-page` stack | It was made for one crate in one repository. It must hold a workspace |
| pkdocs `.claude/skills/align/repos.json` | Three repositories become one. `renamed` gets three new rows |
| pkdocs `INDEX.md`, `BACKLOG.md`, `reference/epic-numbering.md`, `concepts/theory-book-concept.md` | Names, pins, blocks, and § 0 and § 7 of the concept |

Old documents that record a date (pkcore's `CHANGELOG.md`, the pageant report,
EPIC-127a) keep the old names. A GitHub link to an archived repository still
works.

## 8. What changes in the theory-book plan

| Step of § 7 there | After |
|---|---|
| 1. The page stack | Still needed, for a workspace. Its job to report drift between page repositories ends, because there is one |
| 2 and 6. Views in bowery | Still needed for the book. The pages can share their own pictures in `www/shared/` first, and take the views later |
| 3. The lab fixture (EPIC-31) | The same work, in one repository. The Kuhn half can use Leduc's `lab.ts` by path |
| 5. Bring Leduc, then Kuhn, under the stack | Becomes: move each into `pktoy`, which is on the stack |
| 7. `pktoy-clairvoyance` | Becomes a folder: `games/clairvoyance` and `www/clairvoyance` |

## 9. Work, in order

Each step leaves every live page working.

1. **Make `pktoy`** with the stack files of pktoy-cycle, as a workspace with
   no games. Register it in pkdocs.
2. **Move the cycle in.** It is on the stack already. Add the front page. The
   new site is live with one game.
3. **Move Leduc in.** It has lint and the lab contract.
4. **Move Kuhn in.** It is the farthest from the stack. Clippy at pedantic
   and `cargo deny` are new for it, so this step has fixes in it.
5. **Redirect and archive** the three old repositories (§ 6).
6. **Change the names outside** (§ 7). The pkcore audit skill is first.
7. **Take out the shared code**, one piece at a time, with the browser tests
   as the proof: the style first, then the footer and version, then the
   lesson helpers.

Steps 2 to 4 are moves only. No page code changes except paths and links.
An old repository is frozen when its move starts (§ 10, call 8).

## 10. Calls made here

These began as the writer's calls. All were agreed with the document on
28 December 2026. Call 2 was confirmed by name: a new repository.

1. **The name is `pktoy`.** The name is free on GitHub.
2. **A new repository, not a rename of pktoy-cycle.** A rename keeps the
   cycle's history with no work. But then no repository is left at the old
   name to hold the redirect page.
3. **Each game's git history comes with it,** under its new folder, so
   `git blame`, `/huxley` and `/blooper` still work.
4. **One version, and it starts at 0.5.0.** That is above Kuhn's 0.4.1, so no
   page shows a version lower than before.
5. **The pages share their own pictures first** and do not wait for the
   bowery views.
6. **One failing game stops the deploy of all.** That is the gate, and it is
   accepted.
7. **The site paths are `/cycle/`, `/kuhn/`, `/leduc/`.**
8. **An old repository is frozen when its move starts.** From then on, work
   on that game goes to `pktoy` only. Before the move, the builder checks
   that the old repository has no commit that `pktoy` does not have. No open
   work must finish first: EPIC-170 waits for pkcore EPIC-141 in any case,
   and it is then built in `pktoy`. The rest of EPIC-160 and the Kuhn half of
   EPIC-31 are also done in `pktoy`.
9. **No page changes its look in this work.** Step 7 shares only the style
   rules that are the same today. Each game keeps a file for the rules that
   differ. One look for the whole site is a later EPIC, because the browser
   tests do not see a change of look.
10. **The stack's workspace form is not part of this work.** `pktoy` starts
    from pktoy-cycle's stack files, changed by hand for a workspace. A
    workspace form of `rust-page` in folkengine/.claude is a later EPIC
    there, written from what `pktoy` needed.

## 11. Left to the builder

- How the three histories are joined (subtree or filter).
- Which lesson helpers are common enough to share, and their names.
- If the version and reply code that is the same in the three crates becomes
  a small shared crate.
- The look of the front page, past "the games in order, with one line each".
- The words of the redirect pages.

## 12. Open questions

1. Does an archived repository still serve its Pages site? (§ 6) **Yes.**
   pktoy-cycle was archived on 28 December 2026, and its redirects still
   worked more than ten minutes later.
2. Three piles: a mode of the cycle, or `games/piles`? Open before this
   document, and now a smaller question.
