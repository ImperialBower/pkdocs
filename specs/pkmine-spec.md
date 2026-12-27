# pkmine — Design Specification

- **Written:** 23 October 2026 (draft 0.1)
- **Read against:** pkcore `e8fd771` (0.17.3)
- **State:** Planned. Corrected 27 December 2026: six citations of `EPIC-89` now name the Sentinel spike or say that no EPIC exists. In the registry, EPIC-89 is pkcore's Bare-Metal Kernel

**A hand-history warehouse on pkcore: a solid database underneath, Spark-shaped mining on top**
Draft 0.1 · 23 October 2026 · ImperialBower

---

## 0. One-paragraph summary

`pkmine` stores poker hand histories in **DuckDB** — an embedded, ACID, columnar database with native Parquet and Arrow — and makes them minable across every dimension the data carries (site, stake, variant, position, street, stack depth, board, hand class, player, venue, time) and every dimension pkcore can *add* (hand rank at each street, exact or sampled equity, pot odds, player stats, replay consistency). The design rule is the one that runs through Bower: **the canonical record is the source of truth, and every row in the database is a pure function of it.** Ingest is not parsing; ingest is *replaying* the hand through pkcore's own `Replay` cursor, so the warehouse holds unambiguous numbers (chips added, pot before, stack before, amount to call) that the raw records do not. The whole store can be rebuilt from the ledger of records, and anything Spark can read, it can read directly, because the mining layer is Parquet.

---

## 1. What exists today, verified against pkcore `main` @ `e8fd771` (0.17.3)

The schema below maps onto real types, so the inventory matters. Checked 23 Oct 2026:

- **`HandHistory`** (`src/hand_history.rs`, `FORMAT_VERSION = 1`): `hand: HandMeta { id, game: HandVariant, timestamp, source, description }`, `table: TableInfo { name, seats, button, stakes: Stakes { small_blind, big_blind, ante, straddle, bring_in }, betting_structure }`, `players: Vec<PlayerEntry { seat, name, stack, player_id: Option<Uuid>, hole_cards, posted, hole_cards_visibility, withdrawn }>`, `board`, `streets: Streets { preflop, flop, turn, river }`, `results: Vec<ResultEntry { seat, best_hand, hand_rank, outcome, net, pot_won, mucked }>`, `analysis`, `shuffled_deck`. Cards are strings (`"A♠ K♠"`), chips are `f64`. Serde is always on; YAML I/O is behind `hand-histories`.
- **`Action`**: `seat, player_id, action: ActionType { Fold, Check, Call, Bet, Raise, Post, AllIn }, amount, all_in, agent: AgentFidelity`. No street field (implied by the `Streets` slot), no timing field. **A `call` amount may be either chips added or street total; `bet`/`raise`/`all_in` amounts are street totals.** This ambiguity is the single strongest argument for replay-based ingest (§ 4).
- **Replay**: `replay()` → `ReplayResult { final_stacks, is_consistent }`; `cursor()` → `ReplayEvent { Forced, Action, Deal, Return { seat, amount }, Showdown, Award { seat, amount } }`; `validate()` → `Vec<Finding { path, rule: Rule, message }>` with ten rule kinds. Uncalled-bet returns and side pots exist only as replay events; they are not stored in the record. No rake field.
- **Enrichment surfaces**: `HandRank { value: u16, name, class (~300 variants) }`; `EquityRequest`/`EquityReport` (exact below `exact_threshold = 100_000`, else Monte Carlo, seedable); `pot_odds`, `outs`, `the_nuts`; `StatsRegistry::ingest_hand` producing VPIP, PFR, 3-bet, c-bet, WTSD, aggression; `Combos` range parsing. **No board-texture classifier** (`BoardClass` is planned in EPIC-90). **No cheat detector in the crate** (EPIC-90 has not landed; the blind detector lives in pkdealer).
- **Persistence precedent**: `rusqlite` behind the `store` feature, used only for HUP odds and the binary card map. No Arrow, Parquet, DuckDB or Postgres anywhere.
- **Purity posture**: `edition = "2024"`, `rust-version = "1.99.0"`, `make check-purity` blocks `rusqlite`/`zstd`/`std::fs` in lean builds. **The warehouse cannot live in pkcore.** It is a shell crate that depends on pkcore, exactly as pkdealer does.
- **Discrepancy to resolve:** the project's *Open Hand Data* note (19 Oct) describes a `phh` feature (`hand_history::phh`, `PhhImport`, `CardKnowledge`, `NetSource`, DEFECT_040) that replays 36,883 PHH hands. **The importer is not on `main`.** It is on a branch or an unpushed tree. (Checked 26 December 2026: no pkcore branch holds it. The ante fix, DEFECT_040, is on `main`, shipped in 0.17.0.) § 11 assumes it lands; until it does, the PHH source is Pluribus-only via the existing `Plurable` importer.

Two record quirks the ingest must normalise: `HandMeta.timestamp` is documented as ISO 8601 but `from_table_state` writes Unix seconds as a string; and `Outcome::Tie` is never written by the builder, so split pots must be recovered from `Award` events, not `outcome`.

---

## 2. The two decisions that shape everything

### 2.1 Engine: DuckDB, with Parquet as the interchange format

"A solid database" rules out a bag of Parquet files with a query engine on top, and "Spark-shaped mining" rules out a row store. DuckDB is the engine that satisfies both, and it is the recommendation.

| Candidate | What it gets right | Why not |
|---|---|---|
| **DuckDB** (recommended) | Single-file ACID database; columnar and vectorised, so `GROUP BY position, stake, street` over 10⁸ action rows is a laptop job; reads and writes Parquet natively; Arrow in and out; `duckdb` Rust crate with `bundled` build, `appender-arrow` for bulk load, `parquet` feature; DuckDB is on a **2.0 LTS** line as of Oct 2026, which is the file-format stability guarantee a warehouse wants; readable from Python/Jupyter and PySpark with no Rust in the loop. | It is C++ compiled by `cc` under `bundled` (minutes on first build; the ICU extension is excluded for crates.io size and must be `INSTALL`ed at runtime for timezone work). Single writer per file. `Connection` is `Send` but not `Sync`. |
| PostgreSQL | The canonical solid database; multi-writer; the right transactional store if pkdealer ever writes hands live from many tables. | Row store; analytical group-bys over 10⁸ rows need Citus/columnar/`pg_duckdb`. A service to run. The ops cost buys nothing a single developer with a 20 GB corpus needs yet. Keep it as the live-ingest tier in § 9, not the warehouse. |
| SQLite (`rusqlite`, already in pkcore) | Already a dependency; boring; rock solid. | Row store, no columnar execution, no Parquet. Fine for 10⁵ hands, not for 2×10⁷. |
| DataFusion + Parquet (or Lance) | Pure Rust, Arrow-native, no C++ build; DataFusion is at the 54.x line. | A query engine, not a database: no transactions, no constraints, no in-place updates without a table format (Lance/Iceberg) on top. It is the right *fallback* if the C++ build ever becomes intolerable — and because the mining layer is Parquet, switching costs the shell crate, not the schema. |
| ClickHouse / Spark itself | Scale far beyond the corpus. | Services. Spark remains a *consumer* of the Parquet export via the existing spark4 notebook image, never the foundation. |

Pin the Rust crate to the version line whose DuckDB engine matches the files on disk; check docs.rs against duckdb.org, which disagree by a point release this month (the crate scheme encodes the engine version as `1.MAJORMINORPATCH.x`).

### 2.2 Ledger first: every row is a pure function of a record

The database is **not** the source of truth. The source of truth is the **ledger**: the canonical pkcore `HandHistory` record (YAML, `format_version` 1), content-addressed by `record_hash = SHA-256(canonical bytes)`. The ledger is stored *inside* the DuckDB file (a `record` table of blobs) so the database is self-contained, and can be exported as files. Every other table is a deterministic fold over records, which means:

- `pkmine rebuild` drops every derived table and re-folds the ledger — the Bower move, applied to data. A bug in the enrichment is fixed by rerunning, never by patching rows.
- The fold is a pure function in `pkmine-core` (§ 7) with no I/O, no DuckDB, no Arrow in its public API, and the exhaustive test suite lives there.
- A row can always be traced to its record (`record_hash` on every fact row) and the record to its source (dataset, file, offset). For the Ethical Play Score this is the evidence chain: a verdict about a hand points at the bytes it was computed from.

---

## 3. Schema

Star-shaped: one fact table per grain (hand, seat, seat×street, action, award), small dimensions, enrichment as extra columns on the fact at the grain where it is computed. Chips are **integers** in a per-hand unit with an explicit `chip_scale` (pkcore's `f64` is lossy for cents; HandHQ is in cents, Pluribus in chips). Cards are **cardpack indices** (`UTINYINT`, 0–51) with a 52-row `card` dimension carrying rank, suit, the CKC `u32` and the `Bard` bit; multi-card fields carry both a `LIST` for readability and a `UBIGINT` bitset for set algebra in SQL.

### 3.1 Dimensions

| Table | Key | Columns |
|---|---|---|
| `source` | `source_id` | dataset (`pluribus`, `handhq`, `acpc`, `pkdealer`, `irc`, …), site, format (`pkcore-yaml`, `phh`, `pluribus-log`), licence, ingest_batch, ingested_at, file, offset |
| `venue` | `venue_id` | kind (`online`, `physical`, `arena`, `simulation`), site, room/table name — the Ethical Play Score's venue dimension |
| `player` | `player_id` | pkcore `Uuid` when present; else `(source, name_hash)`; kind (`human`, `bot`, `llm_agent`, `unknown`); display alias. Identity across sites is **not** assumed (§ 12) |
| `card` | `card_idx` | rank, suit, ckc (`u32`), bard bit, glyph |
| `variant` | `variant_id` | `HandVariant` × `BettingStructure` (`holdem/no_limit`, `omaha/pot_limit`, `holdem/fixed_limit{small_bet,big_bet,raise_cap}`) |
| `stakes` | `stakes_id` | sb, bb, ante, straddle, bring_in (chip units), `bb_cents`, stake label (`25NL`, `500NL`) |
| `session` | `session_id` | source, venue, table name, first/last hand time, hand count |

### 3.2 Facts

**`hand`** (grain: one hand) — `hand_id` (surrogate), `record_hash`, `source_id`, `session_id`, `venue_id`, `variant_id`, `stakes_id`, `played_at` (TIMESTAMPTZ, normalised from either ISO 8601 or Unix seconds), `seat_count`, `button`, `dealt_count`, `board[1..5]`, `board_bits`, `streets_reached` (0–4), `went_to_showdown`, `pot_total`, `rake` (nullable, absent from pkcore today), `chip_scale`, `deal_hash` (§ 3.4), `quality` (§ 3.5), `replay_consistent`, `pkcore_version`, `format_version`.

**`seat`** (grain: hand × seat) — `hand_id`, `seat`, `player_id`, `position` (BTN/SB/BB/UTG/UTG+1/MP/HJ/CO, computed from button and seat count), `posted`, `stack_start`, `stack_start_bb`, `stack_end`, `net`, `net_bb`, `hole_cards` (LIST, nullable), `hole_bits`, `cards_known`, `showdown`, `mucked`, `outcome`, `folded_on_street`, `vpip`, `pfr`, `three_bet`, `faced_three_bet`, `cbet_opportunity`, `cbet`, `wtsd`, `won_at_sd`, `won_pot` (bool), `aggressive_actions`, `passive_actions` — the per-hand inputs that `StatsRegistry` sums, stored unsummed so any grouping is a `SUM()`.

**`seat_street`** (grain: hand × seat × street, only where cards are known) — `hand_rank_value` (u16 CKC, 1 = royal), `hand_rank_name`, `hand_rank_class`, `equity` / `win` / `tie` / `method` / `samples` / `seed` (from `EquityReport` against the other known hands or `Random`), `outs`, `is_nuts`. This is the table that turns the store into something a hand-history log cannot be: "win rate of seats holding two-pair-or-better on the turn by stack depth" is one query.

**`action`** (grain: one action, in replay order) — `hand_id`, `seq`, `street`, `seat`, `kind` (`fold`/`check`/`call`/`bet`/`raise`/`post`/`all_in`/`return`), **replay-derived**: `added`, `street_total`, `pot_before`, `stack_before`, `to_call`, `pot_odds`, `spr_before`, `raise_size_bb`, `raise_frac_pot`, `is_all_in`, `players_remaining`, `is_voluntary`; and the agent fidelity fields when present (`model`, `was_coerced`, `intended_kind`, `intended_amount`, `input_tokens`, `output_tokens`). `decision_ms` is a **reserved nullable column** — pkcore's `Action` has no such field and no EPIC plans one yet; the schema is ready the day it lands.

**`award`** (grain: one `ReplayEvent::Award` or `Return`) — `hand_id`, `seat`, `pot_index`, `kind` (`main`, `side`, `split`, `uncalled_return`), `amount`. This is where the cucumber experiment's two findings become visible instead of hidden: a refund is an `uncalled_return` row, never a win.

**`record`** (the ledger) — `record_hash`, `source_id`, `bytes` (BLOB, canonical YAML), `size`, `findings` (LIST of `validate()` findings).

### 3.3 Enrichment that waits on pkcore

`board_class` (per hand × street) is reserved for EPIC-90's `BoardClass`. Until then a SQL view supplies the cheap texture facts from the card columns — paired, trips, monotone/two-tone/rainbow, max connected run, high card — so queries can group by texture today and switch to pkcore's classifier later without changing shape.

### 3.4 `deal_hash`: finding mirrored hands

ACPC plays in duplicate (same deck, seats swapped) and the Sentinel spike notes already identify duplicate/mirrored dealing as the highest-leverage variance reduction. `deal_hash` = hash of the multiset of dealt cards (hole cards + board, seat-independent). A self-join on `deal_hash` pairs every mirrored hand, which makes AIVAT-style and duplicate-pair analyses a query rather than a project.

### 3.5 `quality`: the record's trustworthiness, not the hand's

A bitset computed at ingest: `cards_complete`, `results_present`, `results_consistent` (replay final stacks match the record), `chip_conserved`, `stacks_assumed` (iPoker `inf`), `heads_up_blind_order_odd`, `truncated_log`. The 19 Oct findings (zeroed winnings on three sites, inverted blinds on 24 hands, corrupt finishing stacks on Ongame) are exactly the flags. **Every mining query filters on `quality`, and the default views do it for you.** A hand with bad results is still stored — its actions are fine — it just does not vote on win-rate questions.

---

## 4. Ingest is replay

The fold from record to rows runs the record through `HandHistory::validate()` and the `cursor()` replay, not through its own interpretation of the YAML:

1. **Validate.** Findings are stored on `record.findings`; a record failing `Rule::Unsupported` (stud, draw, straddles the engine cannot replay) is stored in the ledger only and reported.
2. **Replay.** Walk `ReplayEvent`s. `Forced` and `Action` events produce `action` rows with `pot_before`/`stack_before`/`to_call` taken from the replay state, which resolves the call-amount ambiguity once, in one place. `Return` and `Award` produce `award` rows. `Deal` advances the street.
3. **Reconcile.** `final_stacks` against `stack + net`; set `replay_consistent` and the `quality` bits.
4. **Enrich.** For every seat with known cards, evaluate at every reached street; run equity for the field of known hands (exact when the enumeration is under threshold, seeded Monte Carlo otherwise, both recorded); compute pot odds at each voluntary action.
5. **Emit.** Plain row structs, no Arrow, no DuckDB — the shell converts and appends.

The hand that `pkcore` refuses to replay is a finding about pkcore or about the record, and the store keeps both: the 205 table refusals and the ante defect (DEFECT_040) in the 19 Oct run are the kind of thing this pipeline surfaces for free on every ingest.

---

## 5. Mining surface

Three faces over one database, in order of how much Rust they need:

**SQL, directly.** Views ship with the schema: `v_hand_clean` (quality-filtered), `v_seat_position` (seat joined to position, stakes and player), `v_player_stats` (the `StatsRegistry` numbers as a `GROUP BY player_id`, so pkcore's accessors and the SQL agree — a property test in the testkit asserts it), `v_board_texture`, `v_mirrored_pairs`. Examples the store is built to answer in one statement each:

- VPIP/PFR/3-bet by position × stake × site, with hand counts (the sample-size question the 6-max σ re-fit needs).
- **The σ re-fit**: `STDDEV(net_bb)` per hand for 6-max NLHE by stake from HandHQ — a two-line query here.
- Win rate at showdown by `hand_rank_name` on the river, by effective stack depth band.
- Seat-pair co-occurrence by bet level — the stratified counts the Sentinel spike found necessary to avoid false positives, as a self-join on `seat` grouped by `(player_a, player_b, raise_size_bb band)`.
- Uncalled-return share of "winnings" per site, which is the reporting quirk the cucumber findings flagged.

**Parquet, for Spark and everyone else.** `pkmine export --parquet dir/` writes each fact partitioned by `dataset/site/stake/year-month`, with Hive-style paths so PySpark in the spark4 image, Polars, pandas and DuckDB itself read it unchanged. This is the Spark story: the warehouse is the foundation; Spark is one reader of its export when a job wants a cluster.

**Rust and Python.** `pkmine::query` returns Arrow `RecordBatch`es for Rust callers (detectors, Bower chapters, the arena). From Python, `duckdb.connect("hands.duckdb")` plus `pkcore.py` for anything that needs the evaluator in a notebook; the notebook can call pkcore's `EquityRequest` on a batch pulled by SQL — the pkcore.py pattern Bower § 15 already relies on.

Optionally, behind a `udf` feature: pkcore's evaluator registered as a DuckDB scalar function (`vscalar`), so `pk_rank(hole_bits | board_bits)` runs inside the query. Nice, not necessary; the materialised `seat_street` columns cover the common case.

---

## 6. Scale and sizing

Order-of-magnitude, to be measured in Phase 0:

| Corpus | Hands | Seat rows | Action rows | Est. DuckDB size |
|---|---|---|---|---|
| Pluribus | 10 k | 60 k | ~100 k | tens of MB |
| HandHQ 2009 | 21.6 M | ~110 M | ~150–200 M | ~10–25 GB |
| ACPC (deduplicated) | ~300 M | ~700 M | ~1.5 B | ~100–200 GB |
| pkdealer arenas | grows | — | — | — |

HandHQ is the design point: a laptop with an SSD handles it in one file. ACPC is a second tier — stacks reset every hand, so it answers betting-logic questions and nothing about stack dynamics — and is ingested per competition into its own file with the same schema, queried with `ATTACH`. Nothing in the schema changes between tiers; only the file does.

---

## 7. Crate layout

Domain-kernel pattern, same shape as Bower:

| Crate | Purity | Contents |
|---|---|---|
| `pkmine-core` | pure | The fold: `&HandHistory` → `HandRows { hand, seats, seat_streets, actions, awards, quality }`; position computation; chip-unit scaling; `deal_hash`; the error enum (`Unsupported`, `ReplayInconsistent`, `UnknownVariant`, `AmbiguousAmount`, `TimestampUnparsable`, …) with record path and seat on every error. Depends on pkcore (`hand-histories`, `equity`, `player-stats`). No Arrow, no DuckDB, no serde in its public API. |
| `pkmine-testkit` | pure | Textures: every `ActionType`; a multiway all-in with two side pots; an uncalled bet; a split pot; unknown hole cards on a showdown seat; an anted hand; a straddled hand; a hand with `inf` stacks; a heads-up hand with inverted blinds; Omaha; a hand whose log truncates before the river; the four `data/hands/legacy` files; the Pluribus `the_hand.yaml`. Property tests: fold determinism; chip conservation across `action` + `award` for every consistent hand; `v_player_stats` ≡ `StatsRegistry`; a state-coverage report over (variant × betting structure × street reached × quality bit). |
| `pkmine` (bin + lib) | I/O | DuckDB schema and migrations, Arrow appender ingest, `ingest` (YAML dir, Pluribus logs, PHH once it lands, a pkdealer inbox), `rebuild`, `export --parquet`, `stats`, `query` returning `RecordBatch`, the optional `udf` feature. |

`pkmine` is a sibling of pkdealer in the org, never a feature of pkcore; `make check-purity` stays green by construction.

---

## 8. CLI

```
pkmine init     hands.duckdb                      # schema + views
pkmine ingest   --source handhq --site stars --stake 100NL path/         # PHH / YAML / pluribus
pkmine ingest   --watch inbox/                    # pkdealer drops YAML here (§ 9)
pkmine rebuild                                    # drop derived tables, re-fold the ledger
pkmine verify                                     # chip conservation, replay consistency, view ≡ pkcore stats
pkmine export   --parquet out/ [--since …]        # Hive-partitioned, Spark-ready
pkmine stats    [--by position,stake,site]        # the standard report, from the views
pkmine sql      "SELECT …"                        # pass-through
```

---

## 9. Live ingest from pkdealer

pkdealer already produces `HandHistory` YAML via `from_table_state` (and `_with_ids`). The simplest durable path is file-based: pkdealer writes one record per hand into an inbox directory (atomic rename), `pkmine ingest --watch` folds batches into the warehouse. Single-writer DuckDB is a non-issue because there is exactly one writer. The ledger blob is the record pkdealer wrote, so the evidence chain starts at the table.

If arenas ever run many tables on many hosts, add Postgres as the **transactional landing zone** — pkdealer's own analysis doc already sketches an `sqlx` pool — and make `pkmine ingest --from-postgres` one more source. The warehouse schema does not change; a source does.

---

## 10. Where it serves the ecosystem

- **Cheat detection / Ethical Play Score.** Detectors are pure folds over post-reveal records (the custody rule in the Sentinel spike notes). The warehouse is the substrate those folds run against at corpus scale, with venue and player as first-class dimensions and `record_hash` as the evidence pointer. The bet-level stratification that spike found necessary is a `GROUP BY`.
- **Bower.** A chapter of *Controllability* about observability of a data pipeline has a real pipeline to narrate: ingest-is-replay, quality bits, the ledger. `.feature` files from the cucumber experiment can cite real hands by `record_hash`.
- **pkcore itself.** Every ingest run is a conformance pass over tens of thousands of real hands; DEFECT_040 is the proof. `pkmine verify` is a nightly job pkcore gets for free.

---

## 11. Build plan

**Phase 0 — spike (one session).** A throwaway crate: load the 10,000 Pluribus hands via `Plurable` → `HandHistory` → a hand-coded fold → DuckDB appender. Run four queries: VPIP by position, net_bb stddev, showdown win rate by `hand_rank_name`, mirrored pairs by `deal_hash`. Measure file size, ingest rate, first-build time of `duckdb` with `bundled`. Go/no-go on the engine is the deliverable.

**Phase 1 — kernel.** `pkmine-core` fold with replay-derived action columns, chip scaling, quality bits, the error enum; `pkmine-testkit` textures and the property tests. No DuckDB.

**Phase 2 — the database.** Schema, views, `init`/`ingest`/`rebuild`/`verify` over YAML and Pluribus. Golden test: ingest the same directory twice, byte-identical row counts and checksums.

**Phase 3 — enrichment.** `seat_street` (rank, equity, outs), pot odds on `action`, `v_board_texture`, `v_player_stats ≡ StatsRegistry`.

**Phase 4 — mining surface.** Parquet export with partitions, `query` → Arrow, a notebook in the spark4 image reading the export with PySpark and the file with `duckdb`, the standard `stats` report.

**Phase 5 — corpus.** Land the PHH importer on `main`; ingest HandHQ in full; file every replay refusal and inconsistency as pkcore findings; run the σ re-fit.

**Phase 6 — live and detectors.** pkdealer inbox, `decision_ms` once pkcore has the field (no EPIC yet), `board_class` once EPIC-90 ships, seat-pair stratified tables as the first detector feature set.

---

## 12. Open questions

1. **Where is the PHH work?** The 19 Oct note documents a working importer that `main` does not contain. Branch, unpushed tree, or a different repo — it gates Phase 5.
2. **Chip units.** Integer chip units with `chip_scale` per hand (recommended), or follow pkcore's `f64`? Integers make chip-conservation tests exact; they also mean `pkmine-core` scales on the way in and the ambiguity of `0.5 bb` antes is handled once.
3. **Player identity.** One row per `(source, name_hash)` with an optional link table for known cross-site identities, or an identity resolution layer? Recommend the former until the Ethical Play Score needs more.
4. **DuckDB's C++ build.** Acceptable for a tool, but it is the first non-Rust compile in the ecosystem's analysis path. The Parquet export is the escape hatch; decide whether `pkmine` should also run read-only on DataFusion over the export so the no-C-deps posture survives for consumers.
5. **Ledger in the file or beside it?** Blobs in a `record` table keep the database self-contained (recommended); files beside it keep the DuckDB file small and git-friendly. Possibly both, with the blob table optional.
6. **Rake and side pots in `HandHistory`.** The record cannot carry what the engine knows. Should `FORMAT_VERSION 2` add `rake` and an explicit `pots` list so the ledger stops depending on replay to recover them? That is a pkcore EPIC (for its number, see [`epic-numbering.md`](../reference/epic-numbering.md)).
7. **Licensing of the corpus.** HandHQ via the PHH repo is MIT on GitHub; the Zenodo release's own terms govern redistribution. The warehouse file is derived data — confirm before any export leaves the machine.
8. **`decision_ms`.** The column is reserved; the field needs a pkcore EPIC, which nobody has claimed (see [`epic-numbering.md`](../reference/epic-numbering.md)). Sequence that before live ingest so arena hands carry timing from day one.

---

*Spec drafted against pkcore `main` @ `e8fd771` (0.17.3, 23 Oct 2026) and the project notes on hand data sources (19 Oct), the cucumber experiment (2 Oct) and Bower. Engine facts checked 23 Oct 2026: DuckDB 2.0 LTS with the `duckdb` Rust crate (`bundled`, `appender-arrow`, `parquet`); Apache DataFusion 54.x. Nothing here changes pkcore; the store is a sibling crate.*
