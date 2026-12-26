# pkgto-web → a full postflop solver

- **Written:** 28 October 2026 (draft 0.1)
- **Read against:** pkgto-web `064015e` (0.1.6), pkcore `44b484e` (0.20.2)
- **State:** Expanded by EPIC-130 to 139 in pkcore `docs/epics/`

**Gap analysis and roadmap against b-inary's wasm-postflop**
Draft 0.1 · 28 October 2026 · ImperialBower

Sources checked today: `ImperialBower/pkgto-web` @ `064015e` (0.1.6), `ImperialBower/pkcore` @ `44b484e` (0.20.2), `b-inary/wasm-postflop` 0.2.7 and `b-inary/postflop-solver` 0.1.0 (both suspended Oct 2023, AGPL-3.0).

---

## 0. One-paragraph summary

pkgto-web today is a 150-line WASM wrapper around one pkcore function — preflop all-in equity of a hand against a range, looked up in the embedded 15.8 MB `hups.bin` — behind a 600-line vanilla-JS page. wasm-postflop is a 25k-line system: a 12.5k-line vectorised Discounted-CFR engine (`postflop-solver`), 1k lines of WASM glue with a nightly-built multithreaded variant, and an 11k-line Vue/TypeScript app (range editor, tree editor, solver runner, result browser, IndexedDB persistence). pkcore already owns more of the engine than the comparison suggests — river and turn trees, Vanilla/CFR+/DCFR, best-response exploitability, serialisable results, ranges — but its solver is **pairwise** (one traversal per `(oop, ip)` hand pair, `HashMap`-backed, `f64`) where postflop-solver is **vectorised** (one traversal carrying a reach vector per hand, flat `f32` arrays, sorted-strength showdown). That shape difference, not any missing feature, is the wall between "demo" and "power solver": at Pio-preset scale the pairwise design is thousands of times too slow and cannot hold a flop tree. The plan is therefore engine first — a vectorised solver as a sibling crate, verified against postflop-solver as an oracle — and only then the WASM threading and the UI.

---

## 1. Where the three pieces stand

### 1.1 pkgto-web (0.1.6)

- `src/lib.rs`: one `#[wasm_bindgen]` export, `analyze_gto(hero, villain_range) → JSON`, built on `Two`, `Combos`, `Versus::hups_at_deal`, `combined_odds_at_deal`.
- `www/index.html`: 627 lines, no framework, 13×13 range grid display, shareable URL.
- Pins **pkcore 0.11.0**. `main` is 0.20.2; 0.15.0 made the kernel pure by default and put the 15.8 MB chart behind `hup-charts`, which is why the README still reports a 15 MB dev build.
- License **GPL-3**, while pkcore moved to **MIT OR Apache-2.0**. Decide which one the solver app carries before the first PR.
- No board, no postflop, no tree, no solver, no persistence.

### 1.2 wasm-postflop (0.2.7) — the target

| Layer | Size | What it does |
|---|---|---|
| `postflop-solver` | 12.5k lines Rust | DCFR engine (§ 1.3) |
| `rust/{range,tree,solver-st,solver-mt}` | ~1k lines | Four `cdylib`s: range parsing, tree building, single-thread solver, multi-thread solver. The MT build needs **nightly + `-Z build-std`** with `+atomics,+bulk-memory,+mutable-globals,+simd128` and a vendored copy of `wasm-bindgen-rayon`'s pool bootstrap |
| `src/` (Vue 3 + Pinia + Tailwind + chart.js + comlink + dexie) | 11.4k lines TS/Vue | `RangeEditor` (weighted 13×13), `BoardSelector`, `TreeConfig` (1.1k), `TreeEditor` (add/remove lines), `RunSolver` (threads, target exploitability, compression, memory estimate), `ResultNav`/`ResultTable`/`ResultBasics`/`ResultChance`/`ResultGraphs`/`ResultCompare` (strategy, EV, equity, EV-detail per hand per node, per-runout reports), `DbItemPicker` (1.4k: saved ranges/configs in IndexedDB) |
| `server.js` | — | Express with `Cross-Origin-Opener-Policy: same-origin` and `Cross-Origin-Embedder-Policy: require-corp`, the headers `SharedArrayBuffer` needs. Production is Cloudflare Pages (`wasm-postflop.pages.dev`), which can set them; **GitHub Pages cannot** |

Solver runs in a Web Worker over comlink so the UI never blocks; Safari gets the single-thread build.

### 1.3 postflop-solver — what makes it fast

- **Vectorised CFR.** A node is visited once per iteration with a slice of counterfactual reach probabilities for every hand of the acting player; regrets and strategy sums are flat `f32` arrays per node (`sliceop.rs` is hand-rolled SIMD-friendly slice math; `atomic_float.rs` lets rayon threads accumulate).
- **Showdown in O(H log H), not O(H²).** `hand_table.rs` sorts each player's hands by strength on each runout once; `evaluation.rs` sweeps the sorted order accumulating opponent reach, with a `cfreach_minus[card]` per-card correction that removes blocked combos without an inner loop.
- **Isomorphism.** No abstraction, but suit-isomorphic turn/river deals are solved once (a monotone flop skips two of three non-dealt suits).
- **Tree.** `TreeConfig`: per-street, per-player `BetSizeOptions` (pot %, `e` geometric, `a` all-in, `x` previous-bet relative, additive), donk sizes, `add_allin_threshold`, `force_allin_threshold`, `merging_threshold`, `rake_rate`/`rake_cap`; `ActionTree` is editable (`add_line`/`remove_line`) after construction.
- **Memory.** `memory_usage()` before `allocate_memory(compress)`; 16-bit integer node storage with a per-node `f32` scale halves RAM (660 MB vs 1.25 GB on the Pio preset).
- **Extras.** Node locking (`lock_current_strategy`), bunching effect (`bunching.rs`, 1.1k lines, up to four folded ranges), `bincode` save/load with optional zstd, Kuhn and Leduc regression tests.
- **Algorithm.** DCFR with γ = 3.0 and cumulative-strategy reset at powers of 4.

### 1.4 pkcore `analysis::gto` @ 0.20.2 — what already exists

| Piece | Status | Notes |
|---|---|---|
| Ranges | ✅ | `Combos` (unweighted), `WeightedCombos` (0–1 weights), `ComboPairs` → concrete `Twos` on a board, blocker removal |
| Bet sizes | ✅ partial | `BetSize` exact rational fraction of pot; `BetSizings` per street. No geometric, no prev-bet-relative, no all-in |
| Tree | ⚠️ | `GameTree` flat arena; `build_river` and `build_turn` (one chance node per river runout). **No flop builder, no raises** — facing a bet is fold/call only. No donk, all-in thresholds, merging, rake |
| CFR | ✅ | Vanilla, CFR+, DCFR (α 1.5, β 0, γ 2 — DEFECT_030 corrected 0.16.0) |
| Exploitability | ✅ | Best-response traversal, `compute_exploitability` |
| Results | ✅ | `SolverResult` → binary / JSON bytes; `SolverCache` keyed by config hash (native only) |
| Traversal shape | ❌ | `Solver::iterate` loops `for (oop_hand, ip_hand) in hand_pairs` and traverses the whole tree per pair; `RegretAccumulator` is `HashMap<NodeId, HashMap<Two, Vec<f64>>>`; the turn solver pre-computes a showdown map per `(oop, ip, river_card)` |
| Chance isomorphism | ❌ | 48 river children, all solved |
| Weighted reach in the solver | ❌ | `SolverConfig::new` takes `Combos`, not `WeightedCombos` |
| Parallelism | ⚠️ | `parallel` feature exists but the `solver` is single-threaded, and the feature is documented as unavailable on wasm32 |
| Node locking, bunching, compression | ❌ | — |

The documented examples (`examples/gto_solver.rs`) run spots like `AA,KK` vs `QQ,JJ` on a river. That is the right size for the current engine, and the wrong size for a solver product.

---

## 2. The gap, sized

Counting what has to exist and does not:

| Area | wasm-postflop has | pkcore/pkgto-web has | Work |
|---|---|---|---|
| Engine core (vectorised CFR, sorted showdown, f32 arenas) | yes | no | **L** — a rewrite of `solver.rs`/`regret.rs`/`strategy_profile.rs` internals; the public config types survive |
| Flop trees + chance isomorphism | yes | no | **M** |
| Raise lines, all-in rules, donk, merging, geometric/`x` sizes, rake | yes | fractions per street only | **M** |
| Weighted ranges in the solve | yes | types exist | **S** |
| Memory estimate + 16-bit compression | yes | no | **M** |
| Progress/early-stop API (`solve_step`, exploitability per k iterations, `finalize`) | yes | `solve()` to max iterations | **S** |
| Tree editing (add/remove lines) | yes | no | **S–M** |
| Node locking | yes | no | **S** |
| Bunching | yes | no | **L**, optional |
| Save/load | bincode + IndexedDB | `SolverResult` bytes | **S** |
| WASM: single-thread facade | yes | preflop only | **M** |
| WASM: multithread (atomics, build-std, rayon pool, COOP/COEP hosting) | yes | no | **M**, plus hosting change |
| Worker + comlink so UI never blocks | yes | `setTimeout` spinner | **S** |
| Range editor (weighted) | yes | read-only grid | **M** |
| Board selector, tree config, tree editor | yes | no | **M**, **L**, **M** |
| Run panel, result browser (nav, table, basics, chance, graphs, compare) | yes | one matchup table | **L** |
| Saved configs/ranges | yes | URL params | **M** |

Rough total: the engine half is the part that cannot be bought back later; the UI half is large but ordinary. b-inary shipped the whole thing in ~22 months (281 engine commits, 198 app commits) as a near-solo author who had already written an OMPEval-class evaluator. pkcore starts further along on ranges, variants and exploitability, and further behind on the data layout.

---

## 3. Two decisions that shape everything

### 3.1 Where the engine lives

Options:

1. **Inside pkcore** (`analysis::gto`). Already there; purity rules fit (a solver is pure compute). Cost: a 12k-line engine with `f32` SIMD paths inflates pkcore's compile time and its wasm size for every consumer, and the `parallel` story on wasm is pkcore-wide.
2. **Sibling crate `pksolver`** depending on pkcore (recommended). Same pattern as pkdealer and pkmine: pkcore stays the kernel (ranges, boards, evaluation, equity, the existing small solver for teaching and tests), the heavy engine is a sibling with its own testkit, its own `wasm32` adapter, and its own release cadence. pkgto-web depends on `pksolver`. The existing `analysis::gto::solver` stays as the reference implementation the new one is checked against — Bower material, not dead code.

### 3.2 Clean room, with an oracle

wasm-postflop and postflop-solver are AGPL-3.0; pkcore is MIT/Apache. Nothing may be copied — not `sliceop.rs`, not the `cfreach_minus` trick as code. What *can* be done, and should be the first thing done: build postflop-solver locally and use it as a **correctness and performance oracle**. Same ranges, same board, same tree; compare strategy at the root, EV, equity and exploitability after N iterations. The design ideas (vectorised reach, sorted showdown, suit isomorphism, DCFR γ) are from the literature (Brown & Sandholm 2019 for DCFR; the sorted-showdown sweep is the standard "range vs range" trick) and are free to reimplement.

---

## 4. Roadmap

### Phase 0 — measure and decide (one session)

1. Bump pkgto-web to pkcore 0.20.2 and build with `--no-default-features --features equity` so the chart is out of the solver binary; keep the preflop page as a separate entry point with `hup-charts` if it is still wanted.
2. Benchmark `pkcore::analysis::gto::Solver` on a real spot: Pio "3betpotFAST"-sized ranges, a flop → the current engine cannot build it, so a turn spot with both full ranges. Record time per iteration and memory.
3. Build postflop-solver (native, `cargo run --release --example basic`) on the same spot. The ratio is the number the rest of the plan is justified by; expect three to four orders of magnitude.
4. Decide § 3.1 (crate placement) and the license for the app.

### Phase 1 — the engine (`pksolver`, kernel)

Pure crate, no I/O, no serde in the public API, with `pksolver-testkit` alongside.

1. **Data layout.** Flat node arena; per node, contiguous `f32` regrets and strategy sums sized `n_actions × n_hands(player)`; hands indexed `0..H` per player with a `(Two → index)` map built once from `WeightedCombos` on the board. `f64` accumulation only in sums.
2. **Vectorised traversal.** One pass per iteration per player (alternating updates); reach vectors flow down, counterfactual values flow up; regret matching over slices.
3. **Terminal evaluation.** Fold nodes: opponent reach sum minus blocked combos per card. Showdown nodes: per runout, hands sorted by strength (ckc-rs rank) once at build; sweep accumulating opponent reach, with the per-card blocker correction so no `H²` loop appears anywhere.
4. **Trees.** Flop/turn/river builders from one `TreeConfig`: per-street per-player sizes (fraction, geometric, all-in, previous-bet-relative, additive), raise cap, donk sizes, `add_allin_threshold`, `force_allin_threshold`, `merging_threshold`, rake rate/cap. Editable action tree (add/remove line) with plan-time errors for lines that do not exist — same discipline as Bower's § 6.1.
5. **Chance isomorphism.** Group turn/river cards by suit symmetry relative to the known board; solve one representative per class, weight by class size, expand on query.
6. **Solve API.** `memory_usage(compress) → (u64, u64)`; `allocate(compress)`; `solve_step(i)`; `exploitability()`; `finalize()`; `play`/`back_to_root`/`apply_history`; `strategy()`, `equity(p)`, `expected_values(p)`, `expected_values_detail(p)`, `normalized_weights(p)`. Keep `CfrVariant`; add the power-of-4 strategy reset and γ as config.
7. **Compression.** 16-bit storage with per-node scale as a second allocation mode, exactness tested against the `f32` mode.
8. **Node locking** — small once the layout exists.
9. **Tests.** Kuhn and Leduc exact solutions (both have known equilibria); the existing pkcore solver as a second implementation for river spots small enough for it; the postflop-solver oracle for the Pio preset; property tests: strategy rows sum to 1, exploitability monotone-ish in iterations, isomorphic boards give isomorphic strategies, compressed ≈ uncompressed within tolerance; state coverage over (street × sizes × thresholds × rake).

### Phase 2 — WASM facade and threading

1. `pksolver-wasm` (`cdylib`): a `GameManager`-shaped facade returning flat `Box<[f32]>`/`Box<[u16]>` buffers, not JSON — JSON is fine for one preflop table, not for 1,326-hand result sets every click.
2. Single-thread build on stable first; wire a Web Worker + comlink so the UI stays responsive; progress via `solve_step` batches.
3. Multithread build: nightly `-Z build-std` with atomics, a rayon pool bootstrap (write our own or depend on `wasm-bindgen-rayon`, Apache-2.0), SIMD128 on. This is the one place pkcore's "`parallel` is unavailable on wasm32" note has to be revisited — it is true for a default build and false with the atomics target features. Ship both builds and pick at runtime (`crossOriginIsolated`, Safari check), as wasm-postflop does.
4. Hosting with COOP/COEP: GitHub Pages cannot set headers, so either the `coi-serviceworker` shim on Pages or move to Cloudflare Pages / Netlify with a `_headers` file.

### Phase 3 — the app

1. Framework decision: vanilla JS does not survive 10k lines. Vue 3 + Pinia is the proven shape; Svelte is lighter; a Rust UI (Leptos/Dioxus) keeps the stack single-language but has no chart/range-editor ecosystem to lean on. Recommend TS + one framework, with every number computed in Rust.
2. Components, in dependency order: weighted `RangeEditor` (13×13, drag, weight slider, text in/out, presets) → `BoardSelector` → `TreeConfig` → `TreeEditor` → `RunSolver` (threads, target, max iterations, compression, memory warning) → `ResultViewer` family (action nav, per-hand table, basics strip, chance reports per runout, graphs, compare).
3. Persistence: IndexedDB (dexie or raw) for ranges, configs, and finished solves (bincode bytes from the facade).

### Phase 4 — what nobody else has

The point of doing this on pkcore rather than forking a solver:

- **Solve from a hand.** Load a `HandHistory` (pkcore YAML or PHH) and open the solver at the recorded spot with the recorded stacks and pot; pkmine's `record_hash` as the link.
- **Solver-vs-played.** EV loss per decision against the solve — the Ethical Play Score needs exactly this feature set, and it is a fold over `HandHistory` × `pksolver` output.
- **Bunching from data**, not from assumed fold ranges: pkmine can supply the empirical folded ranges per site/stake.
- **Bower chapters.** The engine rewrite is a *Controllability* chapter (observable convergence, state coverage of the tree) and the pairwise → vectorised change is a *Rust for Failers* chapter with a measured before/after.
- **Verifiable solves.** Deterministic iteration order plus a hash of the config, so a published strategy can be reproduced — the Bower reproducibility posture applied to GTO output.

---

## 5. Open questions

1. `pksolver` sibling crate vs. growing `pkcore::analysis::gto` in place (§ 3.1).
2. App license: stay GPL-3, or match pkcore's MIT/Apache so pkdealer and the arena can embed solver output freely.
3. Hosting: keep GitHub Pages with the service-worker COOP/COEP shim, or move to a host that sets headers.
4. UI framework (§ 4, Phase 3.1).
5. Whether the existing pairwise solver stays as a reference implementation or is retired once the vectorised one passes the oracle suite.
6. Bunching: in scope for a first release, or after the pkmine corpus exists to feed it.
7. Preflop: wasm-postflop never does it; pkgto-web's existing `hups.bin` page is a genuine extra. Keep it as a tab, or fold the chart into the solver's range presets.

---

*Everything here was read from source at the commits named above. postflop-solver and wasm-postflop are AGPL-3.0: oracle and reference only, never a source of code.*
