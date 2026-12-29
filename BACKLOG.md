# Backlog of the ImperialBower repositories

> Written by `/mega-backlog` on 26 December 2026. Each repository's own backlog
> is the authority on its items. 🤖 marks a machine suggestion. One private
> repository is left out.

No goal orders this list: the only one,
[pkcore's](https://github.com/ImperialBower/pkcore/blob/main/docs/epics/GOALS.md), has all six deliverables shown.

## Do next

1. **Tag and publish pkcore `0.26.2`** (pkcore) — three fixes to hands and bots
   are on `main`, but crates.io still has `0.26.1`. Every pin bump below waits
   on it. [Changelog](https://github.com/ImperialBower/pkcore/blob/main/CHANGELOG.md)
2. **Make `--preflop-charts solver` work or refuse it** (pkdealer) — the flag is
   accepted and does nothing, because `pkdealer_agent_rules` does not turn on
   pkcore's `equity` feature. [pkcore backlog](https://github.com/ImperialBower/pkcore/blob/main/docs/BACKLOG.md)
3. **Let Python users reach `Ev`** (pkcore.py) — `Ev`, `PotOdds`, `RangeEquity`
   and `BetSizings` are built but not exported, so the `Ev` example in the docs
   fails. Pin the new pkcore at the same time.
   [`__init__.py`](https://github.com/ImperialBower/pkcore.py/blob/main/python/pkcore/__init__.py)
4. **Fix the three lesson bugs** (pkkuhn-mental) — `Group::order(0)` never
   returns, `deal_private` underflows for seat 2 and up, and `ToyRng` gives 53
   bits, not 64. This starts EPIC-79d Phase 1. [Backlog](https://github.com/ImperialBower/pkkuhn-mental/blob/main/BACKLOG.md)
5. **Settle pull request #40, "retire embed release"** (pkarena0-web) — open
   since 20 December, conflicts with `main`, and its `test` check fails.
   [PR #40](https://github.com/ImperialBower/pkarena0-web/pull/40)
6. **Finish EPIC-06, Funky Extraction** (cardpack.rs) — Phases 0–2 are
   published. Left: remove `funky` in `0.12.0`.
   [EPIC-06](https://github.com/ImperialBower/cardpack.rs/blob/main/docs/EPIC-06_Funky_Extraction.md)
7. **Bump bowery, then bower, to pkcore `0.26`** (bowery, bower) — bowery's
   public API carries pkcore types, so bower cannot move first. See
   **Release and pin order**.
8. **EPIC-111, Views** (bowery) — the first shared drawings for the theory
   book's pages; three later steps wait on it.
   [EPIC-111](https://github.com/ImperialBower/bowery/blob/main/docs/EPIC-111_Views.md)
9. **EPIC-31, Lab Specs** (bower, pktoy) — the Leduc part is
   merged. The Kuhn part is next, now inside `pktoy`; it need not wait for EPIC-111.
   [EPIC-31](https://github.com/ImperialBower/bower/blob/main/docs/EPIC-31_Lab_Specs.md)
10. **EPIC-45, Bot Evaluation Format** (pkdealer) — 🤖 looks unblocked. It waits
    on a deck-replay call named `set_next_deck`; pkcore has had
    `start_hand_with_deck` since `0.20.0`. Confirm that it is enough. EPIC-41
    waits on the same thing. [EPIC-45](https://github.com/ImperialBower/pkdealer/blob/main/docs/EPIC-45_Bot_Evaluation_Format.md)

## Across repositories

### Release and pin order

pkcore is `0.26.2` on `main`, `0.26.1` on crates.io.

| Step | Repository | Pins pkcore | Note |
|---|---|---|---|
| 1 | pkcore | — | Publish `0.26.2` |
| 2 | pkcore.py | `0.26.0` | With item 3 above |
| 3 | bowery | `0.25.1` | Release it, so bower can follow |
| 4 | bower | `0.25.1` | Bump pkcore and bowery together |
| Any time | pkdealer, pktui, pkarena0-web | `0.25.1` | |
| Any time | pkkuhn-mental | `0.23` | Dependabot's [PR #3](https://github.com/ImperialBower/pkkuhn-mental/pull/3) goes only to `0.25.1` |
| Any time | pkgto-web, pkcore.js | `0.11.0` | Furthest behind, so expect code changes. pkcore.js uses `store`, which changed in `0.23` and `0.24` |
| None | pktoy | `0.27.1` | One pin for the three games |
| None | pkmental | path | Follows the source |

### Shared work

- **The theory book.** Order in
  [`theory-book-concept.md`](concepts/theory-book-concept.md) § 7: the page
  stack (in the dev-playbook; built 27 December, except the parts that wait
  for the next two), EPIC-111 (bowery), EPIC-31 (bower; its Leduc part
  is merged). The three toy games are one repository and one site since
  28 December, all on the stack: [`pktoy`](https://github.com/ImperialBower/pktoy);
  [EPIC-160](https://github.com/ImperialBower/pktoy/blob/main/docs/EPIC-160_The_Three_Card_Cycle.md)
  waits only for a reader who knows no maths, and then two links. The book
  itself starts with two spikes in bower:
  [EPIC-32](https://github.com/ImperialBower/bower/blob/main/docs/EPIC-32_SPIKE_Plain_Book.md) and
  [EPIC-33](https://github.com/ImperialBower/bower/blob/main/docs/EPIC-33_SPIKE_Formula_Links.md), which need not wait.
- **EPIC-79, Mental Poker** (pkcore, pkmental, pkkuhn-mental). pkmental's
  engine glue waits on pkcore EPIC-79b Phase 3. 🤖 pkcore's backlog calls
  EPIC-79b superseded by EPIC-84, so decide which one carries that phase.
  EPIC-79d needs two decisions: 5 (group and library) and 10 (external review).
  [Progress](https://github.com/ImperialBower/pkmental/blob/main/docs/EPIC-79_Mental_Poker_Progress.md)
- **EPIC-81, ckc-rs as pkcore's kernel** (pkcore, ckc-rs). Its table still
  calls publishing `ckc-rs` `0.2.0` the blocker, but that was published on 19
  September. [EPIC-81](https://github.com/ImperialBower/pkcore/blob/main/docs/epics/EPIC-81_Ckc_Rs_Dependency.md)
- **EPIC-43, PokerBench** (pkcore, pkdealer). pkcore's half is built; the
  pkdealer harness is not. [EPIC-43](https://github.com/ImperialBower/pkdealer/blob/main/docs/EPIC-43_PokerBench_Integration.md)
- **EPIC-120, 121 and 122** (pkcore) were asked for by bowery.
- **EPIC-52, Bot X-Ray** (pkarena0-web): Phase 2 needs a `DecisionTrace` in
  pkcore, which has no EPIC yet.

### Repositories to create first

| Repository | What waits on it |
|---|---|
| `pksolver` | [EPIC-130](https://github.com/ImperialBower/pkcore/blob/main/docs/epics/EPIC-130_Reference_Spot.md) to EPIC-139. 130 gates the block; 139 also waits on pkmine Phase 5 |
| `pkmine` | [`pkmine-spec.md`](specs/pkmine-spec.md) |
| `pkgate` | [EPIC-50](https://github.com/ImperialBower/pkcore/blob/main/docs/epics/EPIC-50_Transport_Gateway.md) to EPIC-53 in pkcore |

## By repository

### pkcore

[Backlog](https://github.com/ImperialBower/pkcore/blob/main/docs/BACKLOG.md) ·
[120 open debt items](https://github.com/ImperialBower/pkcore/blob/main/docs/TECHNICAL_DEBT.md) · 96 code markers

- Known defects: `Seats::reset_state_in_hand` resets all-in seats;
  `examples/preflop.rs` inserts rows twice; hand-history checks do not verify
  Omaha results.
- 🤖 Two bot bugs found during `0.26.2`: Omaha bots have no correct hand value
  after the flop, and a dead small blind shifts every position by one.
- Run a new Aikido pentest of `main` to close DEFECT_051.
- Planned, nothing blocking:
  [EPIC-120](https://github.com/ImperialBower/pkcore/blob/main/docs/epics/EPIC-120_Suit_Specific_Ranges.md),
  [EPIC-121](https://github.com/ImperialBower/pkcore/blob/main/docs/epics/EPIC-121_Hand_Categories.md),
  [EPIC-122](https://github.com/ImperialBower/pkcore/blob/main/docs/epics/EPIC-122_Exact_Equity.md),
  [EPIC-125](https://github.com/ImperialBower/pkcore/blob/main/docs/epics/EPIC-125_Dioxus_Spike.md),
  [EPIC-126](https://github.com/ImperialBower/pkcore/blob/main/docs/epics/EPIC-126_Lean_Proofs.md),
  [EPIC-140](https://github.com/ImperialBower/pkcore/blob/main/docs/epics/EPIC-140_The_Solvability_Ladder.md).
- Carried, no movement: EPIC-84, 86, 89 to 92, 94.
- Next breaking release: remove 31 deprecated items.
- Issues [#51](https://github.com/ImperialBower/pkcore/issues/51) and
  [#49](https://github.com/ImperialBower/pkcore/issues/49): in no EPIC. Keep or
  close.

### pkdealer

[Backlog](https://github.com/ImperialBower/pkdealer/blob/main/docs/BACKLOG.md), written in June ·
[15 open debt items](https://github.com/ImperialBower/pkdealer/blob/main/docs/TECHNICAL_DEBT.md)

- [EPIC-70](https://github.com/ImperialBower/pkdealer/blob/main/docs/EPIC-70_Collusion_and_Cheat_Detection.md), cheat
  detection: built, but the live detector has never run against a live arena and
  the calibration results are pending.
- [EPIC-41](https://github.com/ImperialBower/pkdealer/blob/main/docs/EPIC-41_Reproducible_Scenarios.md), Reproducible
  Scenarios: not started.
- EPIC-44: OpenAI and Gemini backends, then more exact pricing. Needs API keys.
- EPIC-40 and EPIC-42: a live smoke test each.

### pkarena0-web

[Backlog](https://github.com/ImperialBower/pkarena0-web/blob/main/BACKLOG.md), 44 commits old; the
adaptive-bots bug it lists is fixed ·
[EPIC index](https://github.com/ImperialBower/pkarena0-web/blob/main/docs/EPICS.md), current ·
[7 open debt items](https://github.com/ImperialBower/pkarena0-web/blob/main/docs/TECHNICAL_DEBT.md)

- Bug: [the game resets when a phone puts the page in the
  background](https://github.com/ImperialBower/pkarena0-web/blob/main/docs/known-issues.md). Deferred in April.
- `0.2.3` is in the changelog but not tagged. PR #40 also claims that number.
- [EPIC-51](https://github.com/ImperialBower/pkarena0-web/blob/main/docs/EPIC-51_Strengthen_Rescope.md), then
  [EPIC-53](https://github.com/ImperialBower/pkarena0-web/blob/main/docs/EPIC-53_Learning_Mode.md),
  [EPIC-54](https://github.com/ImperialBower/pkarena0-web/blob/main/docs/EPIC-54_Player_Mode_Table_Setup.md) and
  [EPIC-55](https://github.com/ImperialBower/pkarena0-web/blob/main/docs/EPIC-55_Coach_Mode.md): Planned.

### bowery

[Backlog](https://github.com/ImperialBower/bowery/blob/main/BACKLOG.md) ·
[22 open debt items](https://github.com/ImperialBower/bowery/blob/main/docs/TECHNICAL_DEBT.md)

- `SmallRng` deals differently on wasm32 and 64-bit for the same seed.
- After EPIC-111, not designed yet: Omaha and stud tables, a hand log,
  pkarena0-web's table on bowery.

### bower

[Backlog](https://github.com/ImperialBower/bower/blob/main/BACKLOG.md) ·
[89 open debt items](https://github.com/ImperialBower/bower/blob/main/docs/TECHNICAL_DEBT.md) · 1 Dependabot pull request

- EPIC-26, Section Media: built on a branch and tabled. Left: one recording,
  then the merge. [EPIC-27](https://github.com/ImperialBower/bower/blob/main/docs/EPIC-27_Media_Hosting.md),
  [EPIC-16](https://github.com/ImperialBower/bower/blob/main/docs/EPIC-16_Editions.md) and
  [EPIC-28](https://github.com/ImperialBower/bower/blob/main/docs/EPIC-28_Book_Home.md) Part B wait on it.
- [EPIC-15](https://github.com/ImperialBower/bower/blob/main/docs/EPIC-15_Scrubber.md), the scrubber: next for readers,
  and nothing blocks it.
- 🤖 The three published books were built by bower `0.2.3`. Rebuilding with
  `0.3.0` changes every commit hash, so choose when.
- Books in progress: *Rust for Failures* (chapter map) and *Hell in a Cell* (44
  editor placeholders on 23 December).
- Next release: remove eight deprecated wrappers.
- Planned: [EPIC-10](https://github.com/ImperialBower/bower/blob/main/docs/EPIC-10_Voice.md) Voice after its spike,
  [EPIC-23](https://github.com/ImperialBower/bower/blob/main/docs/EPIC-23_SPIKE_Sage.md) Sage.

### cardpack.rs

[Backlog](https://github.com/ImperialBower/cardpack.rs/blob/main/BACKLOG.md), August ·
[12 open debt items](https://github.com/ImperialBower/cardpack.rs/blob/main/docs/TECHNICAL_DEBT.md) · 23 code markers ·
10 Dependabot pull requests

- [EPIC-02](https://github.com/ImperialBower/cardpack.rs/blob/main/docs/EPIC-02_Ganjifa.md), Ganjifa decks: planned in
  full, not started.
- The Balatro follow-ons in its backlog, and issue
  [#65](https://github.com/ImperialBower/cardpack.rs/issues/65), belong with
  `buffoonery` now that the engine has moved there.
- Issues [#54](https://github.com/ImperialBower/cardpack.rs/issues/54) logging
  and [#33](https://github.com/ImperialBower/cardpack.rs/issues/33) Georgia Skin.

### The rest

- **pkkuhn-mental** — [backlog](https://github.com/ImperialBower/pkkuhn-mental/blob/main/BACKLOG.md),
  [19 open debt items](https://github.com/ImperialBower/pkkuhn-mental/blob/main/docs/TECHNICAL_DEBT.md). After the bugs:
  the subgroup-check lesson and `verify_log`.
- **pkmental** — after the engine glue: a Bayer–Groth shuffle, and one test
  harness over both backends. 1 Dependabot pull request.
- **pktui** — the move to pkcore `0.25.1` is on `main`, still under Unreleased.
- **pktoy** — [backlog](https://github.com/ImperialBower/pktoy/blob/main/BACKLOG.md)
  (Leduc's), sharing the style and page code
  ([move plan](https://github.com/ImperialBower/pktoy/blob/main/docs/pktoy-move-plan.md), Tasks 7 and 8), and one check left on
  [EPIC-WEB-05](https://github.com/ImperialBower/pktoy/blob/main/docs/EPIC-WEB-05_Learn_The_Math.md),
  the math page: ask someone who knows only the rules to read lessons 1 to 4 and
  say why a Jack bluffs 1/3.
- **pkgto-web** — becomes the pksolver app (EPIC-137).
- **ckc-rs** — [issue #14](https://github.com/ImperialBower/ckc-rs/issues/14)
  SIMD, and [PR #15](https://github.com/ImperialBower/ckc-rs/pull/15) "Align".
- **pknotebook** — 5 Dependabot pull requests.

## Read at

| Repository | Commit | Own backlog |
|---|---|---|
| pkdocs | `60544b9` | None |
| pkcore | `3a9f26b6` | [2026-12-26](https://github.com/ImperialBower/pkcore/blob/main/docs/BACKLOG.md) |
| pkdealer | `f7cad8b` | [2026-12-26](https://github.com/ImperialBower/pkdealer/blob/main/docs/BACKLOG.md) |
| pkarena0-web | `c112306` | [2026-07-15](https://github.com/ImperialBower/pkarena0-web/blob/main/BACKLOG.md) |
| bowery | `0e7e027` | [2026-12-26](https://github.com/ImperialBower/bowery/blob/main/BACKLOG.md) |
| bower | `6c7cf94` | [2026-12-26](https://github.com/ImperialBower/bower/blob/main/BACKLOG.md) |
| cardpack.rs | `95ee243` | [2026-08-25](https://github.com/ImperialBower/cardpack.rs/blob/main/BACKLOG.md) |
| pkmental | `763b069` | None |
| pkkuhn-mental | `114faa2` | [2026-12-13](https://github.com/ImperialBower/pkkuhn-mental/blob/main/BACKLOG.md) |
| pkgto-web | `064015e` | None |
| pktoy | `v0.7.0` | [2026-12-28](https://github.com/ImperialBower/pktoy/blob/main/BACKLOG.md) |
| pktui | `44731df` | None |
| pkcore.py | `dad6de4` | None |
| pkcore.js | `8a7aa05` | None |
| pknotebook | `579cfa1` | None |
| ckc-rs | `3ce5ff3` | None |
