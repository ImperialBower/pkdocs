# pksolver — the solver block (EPIC-130 through EPIC-139)

- **Written:** 28 October 2026
- **Read against:** pkcore `44b484e` (0.20.2), pkgto-web `064015e` (0.1.6)
- **State:** Superseded by EPIC-130 to 139 in pkcore `docs/epics/`, amended there 24 December 2026

> **Provenance.** Drafted 2026-10-28 against `pkcore` `main` @ `44b484e`
> (`0.20.2`, `Cargo.toml:4`) and `pkgto-web` `main` @ `064015e` (`0.1.6`,
> pinned to `pkcore = "0.11.0"`, `Cargo.toml:14`). Expands the roadmap in
> `claude/pkgto-web-solver-roadmap.md` into EPICs in the `docs/epics/` house
> format. Claims **EPIC-130 through EPIC-139** as the block for a new
> downstream repo, `pksolver`, plus the `pkgto-web` app that consumes it;
> `ROADMAP.md` § EPIC Numbering Policy needs the matching line. Everything
> under the block is **MIT OR Apache-2.0**, the same as pkcore; `pkgto-web`
> relicenses from GPL-3 (`Cargo.toml:7`) as its first commit in the block.

## Block summary

- **Builds:** a heads-up no-limit postflop solver that runs at the scale
  people expect from a solver — two full ranges, flop to river, a dozen
  bet lines per street — natively and in the browser, and the `pkgto-web`
  app that drives it.
- **Why:** `pkcore::analysis::gto` already has river and turn trees,
  Vanilla / CFR+ / DCFR, best-response exploitability and serialisable
  results (EPIC-15, EPIC-16). It cannot build a flop tree, has no raises,
  and its `Solver::iterate` (`src/analysis/gto/solver.rs:810`) traverses
  the whole tree once per `(oop_hand, ip_hand)` pair over
  `HashMap<NodeId, HashMap<Two, Vec<f64>>>` storage
  (`src/analysis/gto/regret.rs:94`). That is correct and teachable; it is
  three to four orders of magnitude from a product. `pkgto-web` is one
  exported function over the preflop chart (`src/lib.rs:47`,
  `analyze_gto`) and a 627-line vanilla page.
- **Shape:** a sibling crate, `pksolver`, with a pure kernel
  (`pksolver-core`), a testkit (`pksolver-testkit`) and a browser facade
  (`pksolver-wasm`); `pkgto-web` becomes the app. pkcore is unchanged
  except where EPIC-130 finds a pkcore defect; the existing
  `analysis::gto` solver stays as the reference implementation the new
  engine is checked against.
- **Proves it:** every EPIC ends with a measured number or a byte-exact
  comparison — iteration time, exploitability per iteration, strategy
  agreement with the reference solver and with an independent oracle,
  byte-identical results serial vs. threaded.
- **Status:** Planned. Nothing has landed. EPIC-130 is the gate; nothing
  else starts until its Decision 1 is written down with the ratio behind it.

---

## Block decisions

1. **Sibling crate, not pkcore.** A vectorised `f32` engine with SIMD paths
   and a browser thread pool is 10–15k lines that every pkcore consumer
   would compile and every wasm consumer would download. pkdealer and
   pkmine already set the pattern: the kernel stays the kernel. `pksolver`
   depends on pkcore for ranges (`Combos`, `WeightedCombos`, EPIC-120's
   `HandRange`), boards, cards and the ckc-rs rank; nothing flows back.
2. **The existing solver is not deleted.** `pkcore::analysis::gto::solver`
   is the slow, obviously-correct second implementation: EPIC-131 proves
   the new engine against it on every spot small enough for it to finish.
   It is also Bower material — the pairwise → vectorised change is a
   measured before/after chapter.
3. **Oracle, never source.** An independent third-party solver is run
   locally to check numbers on a fixed spot. Its code is never read for
   implementation and never copied; the algorithms (DCFR, Brown &
   Sandholm 2019; range-vs-range showdown sweeps; suit isomorphism) come
   from the literature and from pkcore's own equity engine, which already
   does isomorphic exact preflop (EPIC-122 Design § 4).
4. **One license.** `pksolver`, `pksolver-wasm` and `pkgto-web` are
   `MIT OR Apache-2.0`. Anything in the pkcore ecosystem — pkdealer bots,
   the arena, pkmine — may embed solver output without a license seam.
5. **Numbers in pkcore's chip units.** `TreeConfig` takes integer chips
   (`u32`) for pot and effective stack and pkcore's rational `BetSize`
   for sizes; no `f64` chips anywhere a chip is counted. Rake is the one
   `f64` rate, applied once at terminals.
6. **Engine before app.** The browser build (EPIC-135/136) and the UI
   (EPIC-137) consume a public Rust API that EPIC-134 freezes. No UI work
   starts against an engine that cannot solve the EPIC-130 reference spot
   in under a minute natively.

---

## Block status

| EPIC | Title | Depends on | Status |
|---|---|---|---|
| EPIC-130 | The Reference Spot — measure, oracle, go/no-go | — | Planned |
| EPIC-131 | The Vectorised Engine — `pksolver-core` kernel | 130 | Planned |
| EPIC-132 | Trees — the full line grammar, flop to river | 131 | Planned |
| EPIC-133 | Isomorphism and Memory — fewer runouts, half the bytes | 131, 132 | Planned |
| EPIC-134 | The Solve API — step, inspect, lock, save | 131–133 | Planned |
| EPIC-135 | The Browser Facade — `pksolver-wasm`, single thread | 134, EPIC-86 | Planned |
| EPIC-136 | Threads in the Browser — atomics build and hosting | 135 | Planned |
| EPIC-137 | The App — `pkgto-web` becomes a solver | 135 (136 optional) | Planned |
| EPIC-138 | Solve from a Hand — hand histories in, EV loss out | 134, pkcore EPIC-93 | Planned |
| EPIC-139 | Bunching from Data — folded ranges from pkmine | 133, pkmine Phase 5 | Planned, last |

---

# EPIC-130: The Reference Spot — measure, oracle, go/no-go (SPOT)

## Summary

- **Builds:** one fixed benchmark spot, pinned fixtures for its correct
  answer, a timing of the existing pkcore solver on it, and the written
  decision that opens the block.
- **Why:** every later EPIC is justified by a ratio nobody has measured.
  The pkcore solver's documented examples are `AA,KK` vs `QQ,JJ` on a
  river (`src/analysis/gto/solver.rs:44-49`). Nobody has timed it on two
  real ranges with a turn to come.
- **Shape:** a `perf/` entry and a `tests/fixtures/spot-130/` directory in
  `pksolver`; nothing in pkcore changes unless the measurement finds a
  defect.
- **Proves it:** the EPIC's output *is* the proof — a table of (engine,
  spot, iterations, seconds, exploitability, peak RSS).
- **Status:** Planned.

## Scope

1. **The spot is fixed for the life of the block.** A 3-bet pot: OOP
   `66+,A8s+,A5s-A4s,AJo+,K9s+,KQo,QTs+,JTs,96s+,85s+,75s+,65s,54s`
   vs IP `QQ-22,AQs-A2s,ATo+,K5s+,KJo+,Q8s+,J8s+,T7s+,96s+,86s+,75s+,64s+,53s+`,
   flop `T♦ 9♦ 6♥`, pot 200, effective stack 900, sizes 60% pot /
   geometric / all-in, raises 2.5×, target exploitability 0.5% of pot.
   Two sub-spots: the same with turn `Q♣` dealt (turn-rooted), and with
   river `7♠` dealt (river-rooted), so the existing solver has something
   it can finish.
2. **Oracle numbers are pinned as fixtures**, not re-derived: root strategy
   per hand, OOP EV and equity at the root, exploitability after N
   iterations, from an independent solver run locally (Decision 3) and,
   for the river sub-spot, from `pkcore::analysis::gto::Solver`.
3. **The measurement is of the function a product would call**
   (`Solver::solve` to a target, not `iterate` alone) — EPIC-122 lesson 6.
4. **`pkgto-web` is unblocked in the same EPIC**: bump to pkcore `0.20.2`,
   build the existing preflop page with `--no-default-features --features
   equity,hup-charts` and record the wasm size; build once more without
   `hup-charts` and record that size. The second number is the solver
   build's budget.
5. **No engine code.** If the measurement tempts a quick fix to
   `Solver::iterate`, it goes in a note, not a commit.

## Work Items

| # | Item | Done when |
|---|---|---|
| 0a | `pksolver` repo scaffold: workspace with empty `pksolver-core`, `pksolver-testkit`, `pksolver-wasm`; `MIT OR Apache-2.0`; `rust-version = "1.99.0"`; `make check-purity` copied from pkcore | `cargo build` green |
| 0b | `pkgto-web` relicense + pkcore bump; two measured wasm sizes in `docs/SIZES.md` | sizes recorded |
| 1a | Fixture: the spot as `spot-130.toml` (ranges, board, pot, stack, sizes) | file |
| 1b | Oracle run; root strategy / EV / equity / exploitability pinned as `spot-130-oracle.json` | fixture |
| 1c | `pkcore::analysis::gto::Solver` on the river sub-spot: iterations to 0.5%, seconds, RSS; on the turn sub-spot: seconds per iteration (it will not reach target) | table in `docs/EPIC-130_RESULTS.md` |
| 1d | River sub-spot: pkcore solver vs oracle, max abs strategy difference, EV difference | numbers in the same table |
| 2 | Decision 1 written: ratio, placement confirmed or revised, EPIC-131 opened | this doc's Status row flipped |

## Verification

1. The three sub-spots parse into pkcore types (`Combos`, `Board`) with no
   manual card translation.
2. The oracle fixtures are loaded by a test, not pasted into one.
3. The results table has a number in every cell or the word *timed out*
   with the cutoff.

---

# EPIC-131: The Vectorised Engine — `pksolver-core` kernel (VECTOR)

## Summary

- **Builds:** the CFR engine that visits each node once per iteration
  carrying a reach probability per hand, over flat `f32` arenas, with
  showdown terminals evaluated by a sorted-strength sweep instead of a
  hand-pair loop. With `pksolver-testkit` alongside.
- **Why:** EPIC-130's ratio. The per-pair design costs
  `O(H_oop × H_ip × nodes)` per iteration and a `HashMap` lookup per
  visit; a reach-vector design costs `O((H_oop + H_ip) × nodes)` plus
  `O(H log H)` per terminal, in contiguous memory.
- **Shape:** `pksolver-core`: no I/O, no serde in the public API, no
  `unwrap` in library code, one `Error` enum. Depends on pkcore
  (`equity`, EPIC-120 `HandRange`) and ckc-rs. Public config types
  **reuse** `pkcore::analysis::gto::solver_config::{BetSize, CfrVariant}`
  and `WeightedCombos`; the engine's internals are new.
- **Proves it:** Kuhn and Leduc exact equilibria; byte-identical strategy
  to the pkcore solver on the river sub-spot within `1e-4` after the same
  iteration count; the EPIC-130 oracle within tolerance; iteration time on
  the turn sub-spot at least 100× the pkcore solver's.
- **Status:** Planned.

## Context — the four things that make it fast

1. **Hands are indices.** On a given board each player's range expands to
   `H ≤ 1326` concrete `Two`s; a `(Two → u16)` map is built once and never
   consulted in the hot loop. pkcore's `ComboPairs` → `Twos` already does
   the expansion (`src/analysis/gto/combo_pairs.rs`).
2. **Nodes own slices.** For an action node with `A` actions and acting
   player with `H` hands: regrets `[f32; A×H]`, strategy sums
   `[f32; A×H]`, laid out action-major so regret matching is a slice op.
   One arena per kind, one offset per node.
3. **Terminals are sweeps.** Fold: opponent reach sum minus the reach
   blocked by each of the acting hand's two cards (a 52-entry per-card
   accumulator). Showdown: hands of both players pre-sorted by ckc-rs
   rank on that runout; walk the merged order accumulating opponent reach
   below the current strength, with the same per-card correction for
   blocked combos. No `H²` loop anywhere.
4. **`f64` only where it sums.** Values are `f32`; accumulations across a
   slice use `f64` temporaries.

## Scope

1. **Determinism.** Same config, same iteration count, same bytes out, on
   one thread or many (reductions in fixed order).
2. **Alternating updates.** Each iteration updates one player's regrets
   while the other's strategy is fixed; `CfrVariant` discounts apply as
   pkcore defines them (`solver_config.rs:53-77`), with DCFR's γ and the
   cumulative-strategy reset at power-of-4 iterations as config.
3. **Weighted ranges.** Reach starts from `WeightedCombos` weights, not 1.0.
4. **The error enum is exhaustive at build time**: empty range after
   blockers, hand overlapping the board, pot or stack zero, sizes that
   produce no legal action, a node with zero hands for its player.
5. **No tree grammar here.** EPIC-131 builds only the trees pkcore already
   builds (river and turn, bet/fold/call) so the comparison with the
   pkcore solver is like-for-like. Raises, flop, thresholds are EPIC-132.

## Domain map

| Domain concept | Code construct | Status |
|---|---|---|
| Concrete hand index | `HandIdx(u16)`, `HandIndex` map | ❌ |
| Node arena | `NodeArena { kind, offset, player, n_actions, child_offset }` | ❌ |
| Regret / strategy storage | `Slab<f32>` with per-node ranges | ❌ |
| Reach vector | `&[f32]` of length `H(player)` | ❌ |
| Sorted showdown order | `ShowdownOrder { ranks: Vec<u16>, order: Vec<HandIdx> }` per runout | ❌ |
| Per-card blocker accumulator | `[f32; 52]` scratch | ❌ |
| CFR variant and discounts | `pkcore::analysis::gto::solver_config::CfrVariant` | ✅ reuse |
| Bet size | `pkcore::analysis::gto::solver_config::BetSize` | ✅ reuse |
| Weighted range | `pkcore::analysis::gto::weighted_combos::WeightedCombos` | ✅ reuse |

## Work Items

| Phase | Item |
|---|---|
| 1 | `HandIndex`, `NodeArena`, `Slab`; river tree built from pkcore `SolverConfig` into the arena |
| 2 | Traversal: reach down, counterfactual values up, regret matching over slices; Vanilla first |
| 3 | Terminal sweeps (fold, showdown); `ShowdownOrder` built once per runout |
| 4 | Turn tree (chance node per river card, no isomorphism yet); CFR+ and DCFR discounts |
| 5 | `pksolver-testkit`: generators for ranges (tight, wide, one-combo, fully-blocked), boards (paired, monotone, rainbow, wheel), pot/stack textures (SPR < 1, SPR > 10); state-coverage report over (street × variant × texture) |
| 6 | Perf: EPIC-130 table gains a `pksolver-core` column |

## Test Plan

- Kuhn poker (3 cards) and Leduc (6 cards, two rounds) via a tiny
  adapter: equilibrium EV within `1e-3` of the known values.
- River sub-spot: strategy vs pkcore solver, `max |Δ| < 1e-4` at equal
  iterations with `Vanilla`; same for `CfrPlus` and `Discounted`.
- Oracle fixtures from EPIC-130 within `0.5%` of pot on EV and `1%` on
  root action frequencies.
- Property: every strategy row sums to 1 ± `1e-6`; exploitability is
  non-negative; reversing the two ranges and swapping positions is not
  the same game and the test asserts that too (a seam that has bitten
  pkcore before — EPIC-122 lesson 5).
- Determinism: two runs, byte-equal arenas.

## Key Files

`pksolver-core/src/{lib,error,hand_index,arena,traverse,terminal,showdown,discount}.rs`;
`pksolver-testkit/src/{ranges,boards,stacks,coverage}.rs`.

## Reuse (do NOT recreate)

`Combos`, `WeightedCombos`, `ComboPairs`, `Twos`, `Board`, `BetSize`,
`CfrVariant`, `ckc_rs` rank; pkcore's `Discounts::for_iteration`
(`solver.rs`) as the specification of the discount schedule.

## Verification

1. `make check-purity` green on `pksolver-core` (no `std::fs`, no serde in
   the public API, no `rayon` type in the public API).
2. The EPIC-130 table shows the turn sub-spot reaching 0.5% exploitability
   natively, with seconds recorded.
3. `cargo clippy --all-targets -- -D warnings` with pkcore's pedantic set.

---

# EPIC-132: Trees — the full line grammar, flop to river (LINES)

## Summary

- **Builds:** `TreeConfig` and an editable `ActionTree`: per-street,
  per-player bet-size options (pot fraction, geometric, all-in,
  previous-bet multiple, additive chips), raise caps, donk sizes, an
  add-all-in threshold, a force-all-in threshold, a merging threshold for
  near-duplicate sizes, and rake rate/cap; a flop builder with a chance
  node for the turn and one per river under it.
- **Why:** pkcore's builders stop at bet/fold/call
  (`game_tree.rs:795`, `build_facing_bet_node`: "Fold, Call (no
  re-raises)") and at the turn (`build_turn`, `:684`). A solver with no
  raise line is not one.
- **Shape:** a tree is a pure value built from `TreeConfig`; editing it
  (`add_line`, `remove_line`) is a function from tree to tree with
  plan-time errors. The arena of EPIC-131 is built from the tree, not the
  config, so an edited tree solves like any other.
- **Proves it:** a line table test (every grammar token → the chip amount
  it yields at a given pot and stack), the EPIC-130 flop spot builds and
  reports its node count, and a removed line is absent from the arena.
- **Status:** Planned.

## Scope

1. **Size grammar, parsed once.** `"60%, e, a"` for bets, `"2.5x"` for
   raises, `"+50"` additive; `e` is the geometric size to the all-in over
   the streets remaining; `a` is all-in. Parsing lives in `pksolver-core`
   and returns `BetSize`-shaped values in chips for the node's pot.
2. **Thresholds are rules, not sizes.** Add all-in when the largest size
   ≤ `add_allin_threshold × pot`; force all-in when the SPR after a call
   ≤ `force_allin_threshold`; drop a size whose chip amount is within
   `merging_threshold` of a neighbour.
3. **Donk sizes** are OOP's leading sizes on turn and river after checking
   through the previous street; `None` means the street's bet sizes.
4. **Rake** reduces the winner's share at terminals, capped; it never
   changes the tree.
5. **Every illegal line is a named error** with the node path: raising
   past the stack, a size that rounds to zero, a line added to a terminal,
   a removed line that does not exist, a flop config with a dealt river.
6. **Chips are integers.** Fractions round half-up to a chip; the test for
   rule 1 pins the rounding.

## Work Items

| Phase | Item |
|---|---|
| 1 | `TreeConfig`, size grammar parser, chip resolution per node |
| 2 | Builders: river, turn, flop; raise lines with cap; thresholds; donks; merging |
| 3 | `ActionTree::{add_line, remove_line, lines}`; `Display` of a line as `B120 → R300 → C` |
| 4 | Terminal payoff with rake |
| 5 | Testkit textures: every grammar token, SPR extremes where force-all-in fires at the root, a merging case where two sizes collapse |

## Verification

1. Line table test passes for pot 200 / stack 900 and for pot 1 / stack 1.
2. EPIC-130 flop spot: node count and memory estimate printed and pinned.
3. `remove_line` then `add_line` of the same line gives a byte-equal arena.

---

# EPIC-133: Isomorphism and Memory — fewer runouts, half the bytes (ISO)

## Summary

- **Builds:** suit-isomorphic chance nodes — turn and river cards that
  are symmetric with respect to the known board and both ranges are
  solved once and weighted by class size — and a second storage mode
  that holds regrets and strategy sums as `i16` with one `f32` scale per
  node.
- **Why:** a flop tree has 45 turns × 44 rivers = 1,980 runouts; on a
  monotone flop two of the three off-suits are interchangeable. Memory on
  the EPIC-130 flop spot in `f32` is in the gigabytes; halving it is the
  difference between a laptop and a server, and between a browser tab and
  an out-of-memory crash.
- **Shape:** isomorphism is a build-time partition of chance children
  into classes; the engine sees one child per class with a multiplicity.
  Compression is an allocation choice made before the first iteration and
  invisible to the API.
- **Proves it:** a monotone flop solves to the same root strategy with and
  without isomorphism (within `1e-5`) in a fraction of the time; the
  compressed mode matches the `f32` mode within a documented tolerance on
  every EPIC-130 sub-spot; `memory_usage()` predicts allocation within 1%.
- **Status:** Planned.

## Scope

1. **Isomorphism is exact, not an abstraction.** Two cards are in one
   class only when swapping their suits maps every hand in both ranges and
   every board card onto a hand/card of equal weight. Rainbow boards with
   suit-specific ranges (EPIC-120) may have no classes; that is correct.
2. **Expansion on query.** Asking for the strategy after a non-representative
   card maps to its representative and permutes the hand index.
3. **Compression tolerance is a pinned number**, measured on EPIC-130,
   not a guess.
4. **`memory_usage(compress) → (bytes, bytes_with_bunching)`** is a pure
   function of the tree; `bytes_with_bunching` is 0 until EPIC-139.

## Verification

1. Monotone-flop test: class count, time ratio, strategy delta pinned.
2. Compressed vs `f32`: max EV delta pinned; a test fails if it grows.
3. Allocation equals the estimate within 1% on all three sub-spots.

---

# EPIC-134: The Solve API — step, inspect, lock, save (SOLVE)

## Summary

- **Builds:** the public surface every consumer (CLI, wasm, pkdealer,
  Bower) programs against: `Game::new(card_config, tree)`,
  `memory_usage`, `allocate(compress)`, `solve_step(i)`, `exploitability()`,
  `finalize()`, `solve(target, max_iter, progress)`; navigation
  (`play(action)`, `back_to_root`, `history`, `apply_history`,
  `available_actions`, `possible_cards`, `current_player`, `is_terminal`,
  `is_chance`); results (`strategy()`, `equity(player)`,
  `expected_values(player)`, `expected_values_detail(player)`,
  `normalized_weights(player)`, `total_bet_amount()`); node locking
  (`lock_strategy`, `unlock_strategy`); and byte serialisation of a
  solved game (pure `to_bytes`/`from_bytes`, with the file wrappers behind
  a `persistence` feature as pkcore does).
- **Why:** EPIC-135's facade and EPIC-137's app are thin only if this is
  complete. pkcore's `SolverResult` (`solver.rs:255`, `to_binary_bytes`)
  packages an equilibrium; a solver product needs the live game.
- **Shape:** one `Game` type owning the arena; results are returned as
  flat `Vec<f32>` indexed by hand index with a `hands(player)` accessor
  that names them. No `HashMap` in the public API.
- **Proves it:** a navigation round-trip (`play` × n, `history`,
  `back_to_root`, `apply_history` → identical results); locked strategy
  is honoured by `solve_step` and the opponent's exploitability moves;
  `from_bytes(to_bytes(g))` equals `g`.
- **Status:** Planned.

## Scope

1. **Exploitability is in pot units and as a fraction of pot**, computed
   by best response against the *average* strategy, every k steps the
   caller chooses — never every iteration by default.
2. **`finalize` is the only normalisation.** Before it, `strategy()` is
   the current regret-matched strategy; after it, the average.
3. **Locking is per node per hand**, survives `solve_step`, and is cleared
   by `unlock_strategy`; a locked node's regrets are not updated.
4. **Serialisation is versioned** (`FORMAT_VERSION`, as pkcore's
   `HandHistory` does) and refuses a config hash mismatch.
5. **A progress callback is a plain `FnMut(Progress)`**; no channels, no
   async in the kernel.

## Verification

1. Navigation round-trip test.
2. Lock test: lock OOP to always-check at the root; IP's exploitability
   after 100 steps is below unlocked.
3. Serialisation round-trip on all EPIC-130 sub-spots; a hand-edited byte
   fails with a named error.
4. `cargo doc` has an example on every public method.

---

# EPIC-135: The Browser Facade — `pksolver-wasm`, single thread (FACADE)

## Summary

- **Builds:** a `cdylib` with a `GameManager` class over EPIC-134: typed
  methods returning flat `Float32Array`/`Uint16Array` buffers (never
  JSON), a `.d.ts` from `wasm-bindgen`, and a Web Worker wrapper so a
  solve never runs on the page's main thread.
- **Why:** `pkgto-web`'s `analyze_gto` returns one JSON string
  (`src/lib.rs:47`); that is fine for 42 matchups and wrong for 1,326
  hands × actions × nodes on every click. EPIC-86 already argued the
  typed-class, no-globals shape for pkcore in the browser; this EPIC is
  that argument applied to the solver and is the first thing to ship
  under it.
- **Shape:** `pksolver-wasm/src/lib.rs` + `worker.ts` + a tiny
  `GameManager` TypeScript client; built with `wasm-pack --target web` on
  stable, `--no-default-features` (no `parallel`, no `hup-charts`).
- **Proves it:** the river sub-spot solves in the browser to 0.5% with the
  page responsive; wasm size recorded against EPIC-130's budget; results
  equal the native run byte for byte.
- **Status:** Planned.

## Scope

1. **No globals.** Two `GameManager`s on one page solve two spots.
2. **Strings in only for ranges, boards and size grammars**; everything
   else is a number or a buffer.
3. **The worker owns the engine**; the page owns the UI; messages are the
   EPIC-134 API, one method per message.
4. **Panics reach the console** (`console_error_panic_hook`) and reach the
   page as an error message, never a hung spinner.

## Verification

1. Browser test (Playwright, as pkarena0-web does) that solves the river
   sub-spot and checks the root EV against the native fixture.
2. Size table: `pksolver_wasm_bg.wasm` release, brotli-compressed.
3. Lighthouse main-thread blocking time under 50 ms during a solve.

---

# EPIC-136: Threads in the Browser — atomics build and hosting (THREADS)

## Summary

- **Builds:** a second `pksolver-wasm` build with `+atomics,+bulk-memory,
  +mutable-globals,+simd128`, a thread pool bootstrapped from Web
  Workers over `SharedArrayBuffer`, runtime selection between the two
  builds, and hosting that sends `Cross-Origin-Opener-Policy: same-origin`
  and `Cross-Origin-Embedder-Policy: require-corp`.
- **Why:** single-threaded wasm is roughly a core's worth of a native
  solve; the flop spot wants all of them. pkcore's note that `parallel`
  is unavailable on wasm32 (`Cargo.toml:114`) is true for a default
  target and false with the atomics features; `pksolver` carries its own
  pool so pkcore's statement stays true.
- **Shape:** nightly `-Z build-std` in CI only; stable builds the
  single-thread variant. The pool is `rayon` behind a wasm-specific
  spawner (the Apache-2.0 `wasm-bindgen-rayon` crate, or a 150-line
  equivalent if its wasm-bindgen pin fights ours).
- **Proves it:** the turn sub-spot in the browser with `n` threads is
  within 2× of native with `n` threads; results byte-equal the
  single-thread build (EPIC-131 determinism); Safari and a non-isolated
  origin fall back to single-thread with a visible notice.
- **Status:** Planned.

## Scope

1. **Hosting is part of the EPIC.** GitHub Pages cannot set the two
   headers; either a `coi-serviceworker`-style shim is committed to
   `www/` or the site moves to a host with a `_headers` file. The choice
   is recorded as a decision with the trade-off (shim = one reload on
   first visit; move = DNS and CI changes).
2. **`crossOriginIsolated` decides at runtime**, never the build.
3. **Thread count is the user's**, defaulting to `hardwareConcurrency`,
   capped by memory estimate.

## Verification

1. CI matrix: stable/single, nightly/multi; both publish.
2. Byte-equality test across thread counts 1, 2, 8.
3. Headers test against the deployed URL in CI.

---

# EPIC-137: The App — `pkgto-web` becomes a solver (APP)

## Summary

- **Builds:** the user-facing solver: weighted range editor (13×13 grid,
  drag paint, weight slider, text in/out, presets), board selector, tree
  configuration (sizes per street per player, donks, thresholds, rake),
  tree editor (add/remove lines with a preview of node count and memory),
  run panel (threads, target, max iterations, compression, memory
  warning, progress and exploitability curve), result browser (action
  navigator with per-action frequency bars, per-hand table with
  strategy/EV/equity, basics strip, per-runout reports on chance nodes,
  graphs, side-by-side compare of two nodes), and saved ranges/configs/
  solves in IndexedDB. The preflop page survives as a tab.
- **Why:** this is the deliverable the block exists for.
- **Shape:** TypeScript + one component framework (decision below), every
  number computed in Rust through EPIC-135's `GameManager`; the app is
  display and persistence only. `www/index.html` is retired.
- **Proves it:** the EPIC-130 flop spot configured, solved and browsed
  end-to-end in the deployed app, with the root numbers matching the
  oracle fixture on screen.
- **Status:** Planned.

## Decisions

1. **Framework.** Vanilla JS does not survive the component count above.
   Candidates: Vue 3 + Pinia (largest ecosystem for grids and charts),
   Svelte 5 (smallest output), a Rust UI (Leptos/Dioxus — single language,
   but no grid/chart ecosystem and a second wasm payload). Default: Svelte
   unless the range editor prototype says otherwise. Decided in Phase 0.
2. **Charts.** One small library; the exploitability curve and the
   per-action bars are the only charts in v1.
3. **Persistence shape.** Ranges as text (the grammar is the file format),
   configs as TOML (EPIC-130's `spot-130.toml` is the first saved config),
   solves as EPIC-134 bytes.

## Work Items

| Phase | Item |
|---|---|
| 0 | Framework spike: the range editor alone, in two candidates; pick |
| 1 | Range editor, board selector, preflop tab moved over |
| 2 | Tree config + tree editor with live node/memory estimate |
| 3 | Run panel over the worker; progress, cancel, exploitability curve |
| 4 | Result browser: navigator, table, basics, chance reports, graphs, compare |
| 5 | IndexedDB persistence; import/export of configs and solves |
| 6 | Deploy; README rewritten; `docs/STACK.md` updated |

## Verification

1. Playwright: load → paste spot-130 → solve → navigate `B120 → C → 7♠` →
   assert numbers.
2. Keyboard-only path through the range editor.
3. A saved solve reloads without re-solving.

---

# EPIC-138: Solve from a Hand — hand histories in, EV loss out (REPLAY)

## Summary

- **Builds:** `Game::from_hand_history(&HandHistory, street)` — open the
  solver at a recorded spot with the recorded ranges (or supplied ones),
  board, pot and effective stack — and `ev_loss(&HandHistory)` — for each
  recorded decision, the EV of the action taken minus the EV of the
  solver's best action, per street and per hand.
- **Why:** this is the thing no standalone solver has: pkcore's
  `HandHistory` (EPIC-93 faithful replay), pkmine's warehouse and the
  Ethical Play Score all want "how far from the solve was this play",
  and the arena wants it for every bot hand.
- **Shape:** a pure function from a replayed `HandHistory` (pkcore's
  `cursor()` gives pot and stack before each action) to a `TreeConfig`
  and `CardConfig`; EV loss is a fold over the finished `Game`. Ranges
  come from the caller; a default of "all hands weighted by preflop chart
  frequency" uses `hup-charts` only on native.
- **Proves it:** the Pluribus `the_hand.yaml` opens on the flop with the
  recorded pot; a hand that calls an all-in with the nuts has zero EV
  loss; the EV-loss column round-trips into a pkmine `action` row.
- **Status:** Planned.

## Scope

1. **Heads-up only in v1.** A multiway hand opens only at the first street
   where two players remain; the error names the street otherwise.
2. **The recorded sizes are added as lines** so the taken action exists in
   the tree; the tree is the user's config plus those lines.
3. **No chip ambiguity.** Pot and stack come from replay events, never
   from the record's `amount` fields (the call-amount ambiguity in
   pkmine § 1).

## Verification

1. Fixture hands: Pluribus `the_hand.yaml`, a pkdealer arena hand, one
   HandHQ hand with known cards.
2. EV loss ≥ 0 for every decision; zero on at least one fixture decision.
3. A pkmine ingest of the fixture carries `ev_loss` without schema change
   beyond one nullable column.

---

# EPIC-139: Bunching from Data — folded ranges from pkmine (BUNCH)

## Summary

- **Builds:** a bunching mode where terminal evaluation counts card
  combinations consistent with up to four folded ranges, and a data path
  where those folded ranges are not assumed but measured — pkmine's
  `v_seat_position` grouped by site, stake and position supplies the
  fold-to-open and fold-to-3-bet ranges.
- **Why:** bunching is the one terminal-node refinement that changes
  answers in 6-max pots, and every existing implementation assumes the
  folded ranges. The warehouse makes them empirical.
- **Shape:** `BunchingData::new(fold_ranges, flop)` precomputed in phases
  with progress; `Game::set_bunching(&data)`; `memory_usage` reports the
  extra bytes. Behind a `bunching` feature; off by default; last in the
  block because it multiplies terminal cost and is useless without data.
- **Proves it:** a two-folded-range spot changes the root strategy in the
  expected direction (fewer bluffs when folders hold the blockers);
  pkmine supplies the ranges with hand counts; the time cost is pinned.
- **Status:** Planned, last. Gated on pkmine Phase 5.

## Verification

1. Bunching off equals EPIC-133's results byte for byte.
2. Monotonic test: adding a folded range of only spades lowers OOP's
   spade-flush-draw bluff frequency.
3. pkmine query that produces the fold ranges is checked in as a view.

---

## Block dependencies

| Depends on | For |
|---|---|
| pkcore `0.20.2` | ranges, boards, `BetSize`, `CfrVariant`, `WeightedCombos`, the reference solver, `HandHistory::cursor` |
| pkcore EPIC-120 | suit-specific ranges in the range editor and the isomorphism rules |
| pkcore EPIC-86 | the typed-class browser-bindings shape; `pksolver-wasm` is its first full instance |
| pkcore EPIC-93 | faithful replay for EPIC-138 |
| pkmine Phase 5 | the corpus for EPIC-139 |
| ckc-rs | the rank in every showdown sweep |

## Compatibility

- pkcore's public API does not change. If EPIC-130 or EPIC-131 finds a
  defect (a `Combos` parse, a `BetSize` rounding), it is filed as a pkcore
  defect with a hand file, as DEFECT_040 was.
- `pkgto-web`'s `analyze_gto` keeps working until EPIC-137 Phase 1 moves
  the preflop page; the URL-parameter format is preserved.

## What the block does not do

- **No preflop solving.** Preflop stays a chart (`hups.bin`) and a range
  editor; a preflop CFR is a different tree and a different block.
- **No multiway solving.** Bunching models folded players; it does not
  make them act.
- **No ICM, no tournaments.** Chip EV only.
- **No accounts, no server.** Everything runs in the browser or in a
  process the user owns; solves are files.
- **No new evaluator.** ckc-rs is the rank. If EPIC-130's profile shows
  the showdown sort dominating, the evaluator comparison in
  `claude/` (28 Oct) is the next EPIC, in ckc-rs, not here.

---

*Drafted 2026-10-28 against the commits named in Provenance. Symbol
references are to `pkcore` `0.20.2` and `pkgto-web` `0.1.6` as they stand
today; the Status table is the only thing in this document expected to
change without a new draft.*
