# Open Hand Data for Testing pkcore

- **Written:** 19 October 2026
- **Read against:** Not recorded
- **State:** Current, except that the `phh` feature it describes (§ 0, § 3) is not on pkcore `main`; checked 26 December 2026 at `74d04b42` (0.26.2). The DEFECT_040 ante fix (§ 3.2) is on `main`

**Sources of real and generated poker hands, and what each is good for testing**
19 October 2026 · ImperialBower

---

## 0. Summary

One source covers most of the ground: the **PHH dataset** from the University
of Toronto. It holds the Pluribus hands, the ACPC competition logs, 21.6M 2009
online hands from HandHQ and a few televised hands, all in one TOML format.
pkcore can now read it (`hand_history::phh`, § 3), so most of this list is one
importer away from being test data.

pkcore already vendors two of the sources: the Pluribus logs in their original
format (`data/pluribus/`, used by EPIC-87) and the UCI hand-classification set
(`data/holding/UCI/`).

| Source | Hands | Variants | Cards known | Results | Licence | In pkcore |
|---|---|---|---|---|---|---|
| PHH dataset — Pluribus | 10,000 | 6-max NLHE | all | finishing stacks | MIT (GitHub repo) | raw logs yes; PHH fixture yes |
| PHH dataset — HandHQ 2009 | 21,605,687 | NLHE 25NL–1000NL | showdowns only | varies by site | MIT (GitHub repo) | 44-hand fixture |
| PHH dataset — ACPC | 341M limit + 279M no-limit (with duplicates) | HU/3-max LHE, HU NLHE | all | per hand | check Zenodo record | no |
| PHH dataset — televised | 5 | NLHE, PLO, badugi, 2-7 TD, short deck | all | none | MIT | all 5 |
| IRC Poker Database | 10M+ | hold'em; other channels (unverified) | showdowns | per hand | research use | no |
| ACPC logs (original site) | as above | as above | all | per hand | research use | no |
| DeepStack vs. pros | ~44,000 | HU NLHE | all | per hand | paper supplement | no |
| Slumbot API | unlimited | HU NLHE | your own | per hand | API terms | no |
| ACPC dealer | unlimited | LHE, NLHE | all | per hand | open source | no |
| UCI Poker Hand | 1,025,010 five-card hands | 5-card category | all | n/a | CC BY 4.0 | yes |

---

## 1. Full hand histories

### 1.1 PHH dataset (recommended starting point)

- **Where:** condensed repo at <https://github.com/uoftcprg/phh-dataset>; the
  full release (v3, 20.3 GB zip) on Zenodo at
  <https://zenodo.org/doi/10.5281/zenodo.10796885>.
- **Format:** PHH, TOML-based. One hand per `.phh` file, many per `.phhs`
  under `[n]` headers. Spec at <https://github.com/uoftcprg/phh-std>, docs at
  <https://phh.readthedocs.io/>.
- **Licence:** the GitHub repo is MIT. Check the Zenodo record's own terms
  before redistributing the full set. HandHQ player names are hashed.
- **Contents:**
  - **HandHQ:** 21.6M NLHE hands, 1–23 July 2009, from Absolute, Full Tilt,
    iPoker, Ongame, PokerStars and PartyPoker, 25NL to 1000NL.
  - **ACPC:** the publicly available competition logs from 2009 onward:
    heads-up and 3-player limit hold'em, heads-up no-limit.
  - **Pluribus:** all 10,000 hands from Brown and Sandholm (2019).
  - **Televised:** the 2023 WSOP $50k PPC final table (83 hands) and a few
    famous hands.
- **Good for:** betting-engine conformance on human play, side pots, uncalled
  bets, rake and refund reporting, stack-size variance (the σ
  re-fit), and Omaha via the PLO hands.
- **Parser reference:** PokerKit (`pip install pokerkit`) reads and writes PHH
  and converts from the raw site formats and the ACPC protocol. It is the
  arbiter when the spec is unclear.

### 1.2 IRC Poker Database

- **Where:** <https://poker.cs.ualberta.ca/irc_poker_database.html>.
- **What:** the IRC poker server's games, 1995–2001, logged by Michael
  Maurer's Observer bot: more than 10 million complete hands, play money,
  strong players (Chris Ferguson among them).
- **Format:** its own per-channel files, not PHH. It needs its own parser.
- **Good for:** a second, independent human corpus with a different
  era's play style, and possibly non-hold'em channels (not verified here).

### 1.3 ACPC logs

- **Where:** the competition ran 2006–2017 and its logs were published on
  <http://www.computerpokercompetition.org/downloads/competitions>. The PHH
  dataset already carries the public ones converted.
- **Caveats:** stacks reset to the starting size every hand, and hands are
  played in duplicate (the same deck dealt with seats swapped).
- **Good for:** huge volumes of clean, complete, bot-vs-bot hands for
  betting-logic and showdown tests. **Not** good for stack-dynamics work.

### 1.4 DeepStack vs. professionals

- **Where:** supplementary materials of the 2017 *Science* paper; see
  <https://www.cs.ualberta.ca/~games/poker/publications/17science-supplementary.pdf>.
- **What:** about 44,000 heads-up no-limit hands; 33 players from 17
  countries.
- **Good for:** heads-up NLHE with every card known.

---

## 2. Generating hands

- **Slumbot.** A publicly playable heads-up NLHE bot with an API, used as a
  benchmark in several open-source projects. Unlimited hands against a strong
  opponent, with your own logging.
- **ACPC dealer server.** The competition's dealer, wrapped by the
  `acpc_dealer` Ruby gem; logs every match it runs.
- **PokerKit.** Simulates every PHH variant and writes PHH. Useful for
  generating textures pkcore cannot record yet (draw games, short deck).
- **pkcore's own bot self-play.** `examples/bot_selfplay.rs` and the
  marathon tests already write pkcore YAML.

---

## 3. Reading PHH in pkcore

The `phh` feature adds `pkcore::hand_history::phh`. `import_phh(text, id)`
and `parse_phhs` + `to_hand_history` turn a PHH record into a `HandHistory`;
`HandHistory::replay` then runs it. `examples/phh_replay.rs` imports and
replays a whole directory and groups the outcomes.

**What it maps:** `NT` (NLHE), `PO` (PLO), `FT` (limit hold'em). Other
variants, straddles, big-blind antes and out-of-position blind posts return a
named error.

**Choices it makes:**

- Players sit in PHH order, `p1` at seat 0, with the button last.
  Heads-up, the small-blind poster is the button.
- Amounts in cents are scaled to whole chips (`PhhImport::scale`).
- Unknown hole cards are filled with unused cards. `CardKnowledge` says
  whether a filled seat reached showdown, which makes the replayed winner
  meaningless for that hand.
- `inf` stacks get a stack that covers every bet (`assumed_stacks`).
- Results come from `finishing_stacks` (checked for sense) or `winnings`.
  Rake is added back when one player took the pot; `NetSource` says which.

### 3.1 First run

Over all 10,000 Pluribus hands and one dataset file per HandHQ site and
stake (36,883 hands in all):

| Outcome | Hands |
|---|---|
| Replayed and consistent with the record | 23,277 |
| Replayed, no usable results in the record | 12,831 |
| Replayed, inconsistent — showdown cards unknown (expected) | 93 |
| Import refused (straddle-like posts, one blind, other variants) | 477 |
| Replay refused by pkcore's table | 205 |
| **Replayed, inconsistent with known cards** | **0** |

All 10,000 Pluribus hands replay exactly.

### 3.2 What it found in pkcore

**DEFECT_040: `HandHistory::replay` dropped hold'em antes.** The hold'em,
Omaha and limit constructors take blinds only, so `stakes.ante` was never
posted. All 934 anted hands came out inconsistent; after the one-line fix,
none do. It also broke the round trip for pkcore's own anted hands, since
`from_table_state` records the ante. Fixed, with a regression test, a
defect-hand file and a defect report.

The 205 replay refusals are the table being right about a bad record:
201 iPoker and PartyPoker logs end before the last player acts, and 4
heads-up hands let the small blind act first on every street.

### 3.3 What it found in the sources

| Site | Quirk |
|---|---|
| Full Tilt, iPoker, PokerStars | `winnings` is often all zeros (2,143 / 4,924 / 3,439 of the sampled hands) |
| iPoker | every starting stack is `inf` |
| Absolute | some hands count an uncalled bet's return as winnings |
| PartyPoker | some split pots record only one side's share |
| Ongame | `finishing_stacks` can be corrupt (a folded player "finishing" on 1.0 of 1,132.70) |
| Ongame, PartyPoker | 24 heads-up hands write blinds `[bb, sb]` |
| several | negative `blinds_or_straddles` entries mark a player posting to re-enter |

These quirks are why pkcore-side assertions should use the invariants that
survive them: chip conservation on every replay, and agreement with the record
only where the record's results and showdown cards are both trustworthy.

---

## 4. Evaluator ground truth

- **UCI Poker Hand** (<https://archive.ics.uci.edu/dataset/158/poker+hand>):
  1,025,010 five-card hands labelled with one of ten categories. It checks
  the category only, not the rank within it, so ckc-rs's exhaustive
  enumeration is the stronger test. It is useful as an independent oracle.
- **Exhaustive enumeration** remains the best evaluator test. All 2,598,960
  five-card hands and the 7,462 equivalence classes are already covered by
  ckc-rs.

---

## 5. Next steps

1. **Pull the full Zenodo release** and run `phh_replay` over all 21.6M HandHQ
   hands and the ACPC logs. Big buckets will surface any further replay gaps,
   as the ante gap did.
2. **Model the import refusals worth supporting.** Out-of-position blind
   posts (374 sampled hands) and missing small blinds (100) are real table
   situations pkcore's engine may need anyway.
3. **Re-fit σ** from HandHQ 6-max stacks by stake.
4. **Use PHH in the cucumber suite** as Gherkin `Examples` sources, so feature
   files can cite real hands.

---

## Sources

- [uoftcprg/phh-dataset (GitHub)](https://github.com/uoftcprg/phh-dataset)
- [A Dataset of Poker Hand Histories (Zenodo)](https://zenodo.org/doi/10.5281/zenodo.10796885)
- [PHH specification](https://github.com/uoftcprg/phh-std) and [docs](https://phh.readthedocs.io/)
- [Recording and Describing Poker Hands (arXiv 2312.11753)](https://arxiv.org/pdf/2312.11753)
- [PokerKit hand history docs](https://pokerkit.readthedocs.io/en/stable/_sources/notation.rst.txt)
- [Michael Maurer's IRC Poker Database](https://poker.cs.ualberta.ca/irc_poker_database.html)
- [Composing Efficient, Robust Tests for Policy Selection — ACPC description (arXiv 2306.07372)](https://arxiv.org/pdf/2306.07372)
- [DeepStack supplementary materials](https://www.cs.ualberta.ca/~games/poker/publications/17science-supplementary.pdf)
- [DeepStack: Expert-Level AI in No-Limit Poker (arXiv 1701.01724)](https://arxiv.org/abs/1701.01724v3)
- [DeepHoldem (Slumbot reference)](https://github.com/ZhaoEnMin/DeepHoldem)
- [ACPC Dealer gem](https://www.rubydoc.info/gems/acpc_dealer/0.0.3)
- [UCI Poker Hand dataset](https://archive.ics.uci.edu/dataset/158/poker+hand)
