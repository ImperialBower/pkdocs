# EPIC numbering across the family

- **Written:** 26 December 2026, moved from pkcore's `ROADMAP.md`
- **Read against:** pkcore `08ec5ce` (0.26.2), bower `310ba2f`; the other repositories' blocks are as pkcore recorded them
- **State:** Current

To prevent number collisions across repos, EPICs are namespaced by
ten-block. Claim a number here before you use it, and update the table below in
the same change.

## Next free number

| Run | Next free |
|---|---|
| pkcore | `EPIC-142` |
| `pkgate` | `EPIC-54` |
| Platform showcase (rooted in pkcore) | `EPIC-62` |
| pkdealer | `EPIC-71` |
| pkarena0-web | `EPIC-100` |
| bowery | `EPIC-112` |
| bower | `EPIC-150` |
| `pksolver` | None. Block full |
| `pktoy` | `EPIC-161` |
| A new block | `EPIC-180` through `EPIC-189` |

This table is the only place that states a next free number.

## Blocks

- **EPIC-00 through EPIC-39** — pkcore-rooted EPICs. Includes pkcore-internal work (`EPIC-25 Range Frequencies`, `EPIC-26 Player Stats`, ...) and cross-repo EPICs where pkcore owns a pointer/contract doc and the downstream repo (pkdealer, pkspectator, pkpy) hosts the implementation (`EPIC-20`–`EPIC-24`).
- **EPIC-40 through EPIC-49** — downstream-app-internal EPICs. **Block full** as of 2026-07-19: EPIC-40–45 live in pkdealer (Local-LLM Backend, Reproducible Scenarios, Dynamic Arena Runner, PokerBench, Token Accounting, Bot Evaluation Format); EPIC-46–49 live in pkarena0-web (Decider Integration, Adaptive Bots, Real Equity WASM, Bot Lineup Difficulty). Note: `EPIC-41` is doubly used — pkdealer's Reproducible Scenarios and pkodds' equity epic (pkcore `RELEASE_AUDIT_0.1.4.md`) — the second historical collision.
- **EPIC-50 through EPIC-59** — `pkgate`-rooted EPICs (networking & security wrapper). pkcore owns the `Principal`/redaction contract docs (`EPIC-50`–`EPIC-53`); the `pkgate` workspace hosts `pkgate_tower`/`pkgate_tokens`/`pkgate_client`.
- **pkarena0-web, registered 2026-10-18:** its run continued past its EPIC-40-block share without an entry in this policy — `EPIC-50`–`EPIC-55` (Decision-Knob Adoption, `strengthen()` Re-scope, Bot Decision Transparency, Learning Mode, Player-Mode Table Setup, Coach Mode) and `EPIC-56 The Embed Build` live in `pkarena0-web/docs/`, **overlapping the `pkgate` block above**. Both runs keep their numbers (renumbering shipped docs breaks commit messages and branch names); a reader of `EPIC-5N` needs the repo to disambiguate, which is the collision this policy exists to prevent. pkarena0-web's next EPIC takes `EPIC-100`, opening **EPIC-100 through EPIC-109** as its own block; `pkgate` keeps 50–59.
- **EPIC-60 through EPIC-65** — platform-wide showcase & AI-observability EPICs rooted in pkcore (`EPIC-60 Showcase`, `EPIC-61 AI-Native Observability`); docs live in pkcore, implementations land across pkdealer/pktui/pkarena0-web. (`EPIC-66 Serialization` and `EPIC-67 Demons` predate the block policy as pkcore specials and stay put.)
- **EPIC-70 through EPIC-78** — pkdealer second downstream block (the EPIC-40 block filled). Claimed 2026-07-20: `EPIC-70 Collusion & Cheat Detection` (colluding bots + live `pkdealer_sentinel` detector). (`EPIC-79 Mental Poker` predates this block as a pkcore spike/special and stays put — it is the *fix* for the spectator-token hole EPIC-70 exploits. Its sub-letters: `79a`, `79b`, `79d` (claimed 2026-12-13, with child `79d-A`); `79c` was superseded by EPIC-82.)
- **EPIC-80 through EPIC-89** — pkcore second internal block, opened once the pkcore run reached `EPIC-39`, the top of its first block. **Retroactively documented 2026-08-29:** the block was in use for a month before it was written down here, which is why the EPICs below were never listed in this policy. In use: `EPIC-81 pkcore on the ckc-rs Kernel`, `EPIC-82 The Betting Kernel` (drafted on `origin/EPIC-79b` @ `6e2aae8`, **never merged to `main`** — reserve the number anyway), `EPIC-83 Table Decelled`, `EPIC-84 Sealed Table via the cardpack Seal Kernel`, `EPIC-85 JavaScript Bindings`, `EPIC-86 Browser Bindings`, `EPIC-87 Pluribus-Format Hand Export`, `EPIC-88 Table Snapshot & Restore` (claimed 2026-08-29 — lifts `EPIC-37` Phase 3 out of the mobile epic because the capability also serves the pkdealer resumable table service and `EPIC-82`'s `apply(state, action)`), `EPIC-89 Bare-Metal Kernel (LITE)` (claimed 2026-09-27 — a `std` feature axis on the one kernel, `#![no_std]` for microcontrollers, no sibling crate). `EPIC-80` was never used. Block full. **Third internal block (EPIC-90 through EPIC-94), updated 2026-10-12:** `EPIC-90 Superuser Countermeasures` and `EPIC-91 Kernel on seL4` were claimed without an entry here; `EPIC-92 Elixir Bindings` claimed 2026-10-12. `EPIC-93 Faithful Replay` claimed 2026-10-19. `EPIC-94 OpenSSF Scorecard Remediation` claimed 2026-10-21. Block full. The pkcore run continues at EPIC-120. (The `EPIC-95`–`EPIC-99` and `EPIC-999` band is pkcore meta — Distinct, The Answers, Philosophy, Glossary, References, ramblings — and is not an allocatable block.)
- **EPIC-110 through EPIC-119** — `bowery` (the `<bowery-table>` poker table control; contract in bower `docs/EPIC-20_Bowery.md`), registered 2026-10-19. In use: `EPIC-110 bowery`, `EPIC-111 Views` (Planned; see [`EPIC-111_Views.md`](https://github.com/ImperialBower/bowery/blob/main/docs/EPIC-111_Views.md)).
- **EPIC-120 through EPIC-129** — pkcore fourth internal block, opened 2026-10-24. Claimed 2026-10-24, numbered in build order: `EPIC-120 Suit-Specific Ranges`, `EPIC-121 Hand Categories`, `EPIC-122 Exact Equity`, `EPIC-123 Dead Cards` (claimed 2026-10-24 — a `dead: Cards` field on `EquityRequest` for folded, burnt and exposed cards; the gap was found by bowery's odds display), `EPIC-124 Kernel Ontology` (claimed 2026-10-26 — `pkcore.ontology.toml`, the kernel's invariants, preconditions, events, argument classes and obligations, checked against the code by the dkskills `/kernel-ontology` skill; supplement `EPIC-124a TableAction Event Log`, 2026-10-27, plans the 25 event cases the check finds), `EPIC-125 Dioxus Spike` (claimed 2026-11-02 — six throwaway Dioxus example apps over pkcore in a standalone `spikes/dioxus/` workspace, outside the pkcore build like `perf/`; ends in a measured go / no-go verdict that answers EPIC-137 Decision 1 and EPIC-21's frontend choice). `EPIC-126 Lean Proofs` (claimed 2026-11-23 — a hand-written Lean 4 model of one hand's betting and settlement in a standalone `proofs/lean/` project, outside the pkcore build like `perf/`; machine-checked theorems for the table invariants INV-1 to INV-4 and INV-50 to INV-52, plus five new ones for termination, progress and settlement; tied to the Rust by replayed seeded traces; an Aeneas extraction spike is gated behind it). `EPIC-127 Leduc Poker and the Game Trait` (supplement `EPIC-127a Leduc in the Browser`, 2026-12-24, built as `pktoy-leduc`, the Leduc twin of `pktoy-kuhn`), `EPIC-128 The Algorithm Bench`, `EPIC-129 The River Oracle` (all three claimed 2026-12-24 and built in `0.26.0` — the gaps found by comparing pkcore with `noambrown/poker_solver`, see [`ANALYSIS_Noam_Brown_Poker_Solver.md`](https://github.com/ImperialBower/pkcore/blob/main/docs/analysis/ANALYSIS_Noam_Brown_Poker_Solver.md): an `ExtensiveGame` trait with Leduc and a generic best response, built in `0.26.0`; textbook CFR, CFR+, Linear CFR, DCFR, seeded MCCFR and Fictitious Play behind a `tabular` feature (built in `0.26.0`); and the subgame JSON, weighted ranges and a recorded cross-check of the reference solver against an independent river solver. They sit in pkcore, not in the pksolver block, because none of them is the fast engine). Block full. The pkcore run continues at EPIC-140.
- **EPIC-130 through EPIC-139** — `pksolver` (a downstream heads-up postflop solver: `pksolver-core`, `pksolver-testkit`, `pksolver-wasm`) and the `pkgto-web` app that consumes it, claimed 2026-10-28. All ten are drafted: `EPIC-130 The Reference Spot` (the gate, and home of the block-level decisions), `EPIC-131 The Vectorised Engine`, `EPIC-132 Trees`, `EPIC-133 Isomorphism and Memory`, `EPIC-134 The Solve API`, `EPIC-135 The Browser Facade`, `EPIC-136 Threads in the Browser`, `EPIC-137 The App`, `EPIC-138 Solve from a Hand`, `EPIC-139 Bunching from Data`. The docs live in pkcore `docs/epics/` until the `pksolver` repo exists (EPIC-130 item 0a moves them). Block full.
- **EPIC-140 through EPIC-149** — pkcore fifth internal block, opened 2026-12-24. `EPIC-140 The Solvability Ladder` (claimed 2026-12-24, Planned — a game with dials, `LadderGame`, and a harness that solves a ladder of small poker variants and reports size, cost to solve, and how many hands a solver needs before its edge shows over luck; see [`EPIC-140_The_Solvability_Ladder.md`](https://github.com/ImperialBower/pkcore/blob/main/docs/epics/EPIC-140_The_Solvability_Ladder.md)). `EPIC-141 The Sampling Family` (claimed 2026-12-28, Complete in `0.29.0` — chance sampling, outcome sampling and public chance sampling in `analysis::tabular`, a way for a game to say which deals are public, a count of public states, and a record of what one walk entered; see pkcore `docs/epics/EPIC-141_The_Sampling_Family.md`; the measurements behind it are in [`cfr-sampling-reference.md`](cfr-sampling-reference.md)).
- **EPIC-150 through EPIC-159** — `bower`, registered 2026-12-26. None used yet. Its earlier EPICs keep their numbers; see [Outside the policy](#outside-the-policy).
- **EPIC-160 through EPIC-169** — `pktoy`, registered 2026-12-27 for what was then `pktoy-cycle`; the toy-game pages became one repository on 2026-12-28. In use: `EPIC-160 The Three-Card Cycle` (In progress, live since 2026-12-27: five lessons on regret matching, and the game they need; the document is in `pktoy/docs/`). Kuhn's `EPIC-WEB-NN` run, in the same folder, stays outside the blocks.
- **EPIC-170 through EPIC-179** — `pktoy`, registered 2026-12-28 for what was then `pktoy-leduc`. New `pktoy` EPICs use the block above first. In use: `EPIC-170 Four Ways to Walk the Tree` (Planned — a third page with six lessons on what each CFR sampling method plays in one walk: everything, one public card, one deal or one hand; it waits for pkcore EPIC-141; drafted in `pktoy/docs/EPIC-170_Four_Ways_To_Walk.md`). Its first page, EPIC-127a, keeps its pkcore number.
- Future downstream repos (`pkspectator`, `pktui`, etc.) get their own ten-block if/when they accumulate internal EPICs — claim the next free block, `EPIC-180` through `EPIC-189`, here.

## Outside the policy

- **bower's first run.** Before it took a block, bower numbered its own EPICs:
  `EPIC-01` to `EPIC-33` are in `bower/docs/`, and they keep their numbers. All
  of them overlap pkcore's first block (pkcore's
  `EPIC-32` is Seven-Card Stud Hi and its `EPIC-33` is Razz). Say "bower
  EPIC-32" whenever the repository is not obvious. The run is closed: bower's
  next EPIC is `EPIC-150` (decided 2026-12-26).

## Why

The split keeps `EPIC-NN` unambiguous in any commit message, branch name, or PR title without requiring repo context. Historical note: `EPIC-25` briefly collided (pkcore = Range Frequencies, pkdealer = Local-LLM Backend); pkdealer's was renumbered to EPIC-40 on 2026-05-25. pkdealer then used the number again, for `EPIC-25 Arena Hand Recorder & Session Export`. Most of it has shipped, so both keep the number: say "pkdealer EPIC-25" when the repository is not obvious.
