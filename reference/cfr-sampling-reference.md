# CFR sampling variants: vanilla, chance, outcome, external, public chance

- **Written:** 28 December 2026
- **Read against:** pkcore `657ca1c2` (0.27.1) and pktoy-leduc `ac27007` (0.3.0) for § 3 and § 5; the rest is from the papers
- **State:** Current

**Breakdown, measurements and references**
28 December 2026 · ImperialBower

This is the companion to
[`cfr-variants-reference.md`](cfr-variants-reference.md). That note covers one
axis: how past regrets are discounted (CFR, CFR+, Linear CFR, DCFR). This note
covers the other axis: **how much of the game one iteration walks**. The two
axes are independent. Any row here can in principle be combined with any row
there, with the limits § 2.6 lists.

The three papers were read as PDFs on this date, and each statement marked
[1], [2] or [3] was checked against the text. Statements marked *from memory*
were not checked. The numbers in § 3 were measured on this date with a
throwaway crate. Update rules are written in this note's own words; check
exact notation against the PDFs before encoding anything.

## In brief

- Each variant leaves out one more thing: vanilla nothing, PCS all public
  cards but one, CS all deals but one, ES all of the other player's replies
  but one, OS everything but one hand (§ 1).
- **Leduc can show what PCS is. It cannot show PCS winning.** Counted in
  states visited, PCS is last of the five on Leduc at every budget measured
  (§ 3.3).
- On Leduc, sampling wins only early. At 10⁵ states ES is at 0.43 and vanilla
  at 1.30. At 10⁸ states vanilla is at 0.0037 and the best sampled row, ES, at
  0.0087.
- PCS is made for games with many public cards and many private hands. Leduc
  has three public ranks, so drawing one saves little (§ 3.5).
- **A longer deck does not rescue PCS, and it does make sampling pay.** With
  13 ranks, PCS is still last, and vanilla still beats it in both cost units.
  But ES, CS and OS all pass vanilla, ES by five times at 10⁹ states (§ 3.7).
- What a longer deck does for PCS: counted in public states, its lead over CS
  grows from 4 times to 10 times. Showing PCS in front probably needs many
  more public outcomes than one card gives, and the vector walk.
- The numbers of §§ 3.1 to 3.7 are from a throwaway crate. pkcore EPIC-141
  built the solvers (`0.29.0`) and measured again (§ 3.8). Four of the five rows
  agree. Chance sampling on Leduc is better in pkcore.

---

## 1. One question separates them

Every variant runs the loop of the companion note at each information set:
regret matching, a walk that gives each action a value, a regret update, an
average-strategy update. They differ only in the walk.

A game has five kinds of branching, seen from the player whose regrets are
being updated ("me"). A walk either takes **all** branches of a kind, or draws
**one**.

| Variant | My private cards | Their private cards | Public cards | Their actions | My actions | From |
|---|---|---|---|---|---|---|
| **Vanilla CFR** | all | all | all | all | all | [1] |
| **Public chance sampling (PCS)** | all | all | one | all | all | [3] |
| Opponent-public chance sampling (OPCS) | all | one | one | all | all | [3] |
| Self-public chance sampling (SPCS) | one | all | one | all | all | [3] |
| **Chance sampling (CS)** | one | one | one | all | all | [1], named in [2] |
| External sampling (ES) | one | one | one | one | all | [2] |
| **Outcome sampling (OS)** | one | one | one | one | one | [2] |

Read downwards, each row draws one more thing. Vanilla draws nothing. Outcome
sampling draws everything, so its walk is one play of the game.

**Why a sampled walk still gives the right answer.** [2] puts every row in one
frame, Monte Carlo CFR. Split the ends of the game into blocks. Each iteration
draws one block and walks only the ends in it. Each value is divided by the
chance that its end was drawn. The sampled regret is then right on average,
and the proofs of [1] carry over with a wider bound. A row of the table is a
choice of blocks: one block for vanilla, one block per deal for CS, one block
per public card for PCS, one block per end for OS.

**What sampling costs.** A draw adds noise. A walk that draws more is cheaper
and noisier. The whole subject is the trade between the two.

## 2. The variants

### 2.1 Vanilla CFR

[1] defines counterfactual regret and proves that lowering it at each
information set on its own lowers overall regret. One iteration walks every
state. It has no random part, so two runs agree bit for bit.

### 2.2 Chance sampling (CS)

One iteration draws every chance outcome: both players' private cards and the
public cards. It then walks every action of both players for that one deal.

- It is in [1] itself. The limit hold'em experiments there did not walk every
  deal: "we sample deterministic actions for the chance player". One draw was
  a joint bucket sequence for the two players.
- [2] names it chance-sampled CFR and shows that it is one member of the Monte
  Carlo family.
- No correction factor is needed. Chance is drawn with its own odds, which
  cancel against the chance part of the reach.
- The terminal work is `O(1)`: one hand against one hand [3].

### 2.3 Outcome sampling (OS)

One iteration draws one end of the game: one deal and one action at each
decision. It updates only the information sets on that path.

- From [2].
- The path must be able to reach every end, so the updating player explores.
  [2] used an epsilon-greedy profile: with probability ε pick an action evenly,
  otherwise follow the current strategy. Their finding: "ϵ = 0.6 worked well
  across all games".
- Each update is divided by the chance of the whole path. A rare path gives a
  large update. This is the noisiest row of the table.
- It needs no model of the game beyond the ability to play one hand. From
  memory: that is why it is the base of online and model-free methods.

### 2.4 External sampling (ES)

One iteration draws chance and the other player's actions, and walks all of
the updating player's actions. From [2], which proves that it needs the same
order of iterations as vanilla CFR while each iteration is far cheaper.

It is not one of the four this note was written for. It is here because pkcore
already has it (`ExternalSampling`) and because it sits between CS and OS.

### 2.5 Public chance sampling (PCS)

One iteration draws only the public cards. It walks every private deal for
both players, and every action.

- From [3], which calls it the paper's core contribution, and defines OPCS and
  SPCS beside it as the two half-way forms.
- **The walk carries vectors.** Neither player sees the other's private cards,
  so a player's action odds do not depend on them. The walk goes through the
  public tree once. It passes down one reach probability per private hand for
  each player, and passes up one value per private hand [3].
- **The terminal trick.** With `n` private hands each, a showdown looks like
  `n²` comparisons. Where payoffs have structure, such as a ranking of hands,
  the same values come from `O(n)` work [3]. This is what makes a PCS
  iteration affordable.
- **With no public chance, PCS is vanilla.** [3] says so of the dice game
  Bluff: "one iteration of PCS is equivalent to a full iteration of vanilla
  CFR". The same holds for Kuhn poker (§ 3).
- [3] compares by **time**, not by states. PCS beat CS in two small hold'em
  games and in the larger abstractions of Texas hold'em. In the smallest
  abstraction CS was faster.

### 2.6 Combining with the discounting axis

From the companion note, and not re-checked here: CFR+ and DCFR do not combine
well with sampling; Linear CFR does. pkcore's `ExternalSampling` offers plain
and linear weighting only.

## 3. Measured on Kuhn and Leduc

Measured 28 December 2026 with a throwaway crate on pkcore `657ca1c2`. The
crate was not kept; pkcore EPIC-141 builds the real solvers and repeats the
measurement.

How it was measured:

- Vanilla, PCS, CS and OS were written in the crate, over pkcore's
  `ExtensiveGame`. ES is pkcore's own `ExternalSampling`.
- Every algorithm alternates: one walk updates one player. Nothing is pruned.
  A **state** is counted each time a walk enters it.
- A **public state** is what someone who sees no private card can tell apart.
  It is counted once per walk.
- The number in each cell is exploitability from pkcore's
  `BestResponse::nash_gap`, in chips per hand. Lower is better.
- Sampled rows are the mean of seeds 1 to 10. Vanilla has no seed.
- OS explores with ε = 0.6, for the updating player only.
- Check: after 50 iterations the crate's vanilla walk and pkcore's `Cfr`
  (`Vanilla`, `Alternating`) agree to nine decimals on both games
  (0.015176602 on Kuhn, 0.189083466 on Leduc).

### 3.1 What one walk touches

| | Kuhn | | | Leduc | | |
|---|---|---|---|---|---|---|
| | States | Public states | Info sets updated | States | Public states | Info sets updated |
| Whole game | 55 | 10 | 6 of 6 | 9,451 | 241 | 144 of 144 |
| Vanilla | 55 | 10 | 6 | 9,451 | 241 | 144 |
| PCS | 55 | 10 | 6 | 3,451 | 91 | 54 |
| CS | 10 | 10 | 2 | 91 | 91 | 18 |
| ES | 6.3 | not counted | not counted | 21.3 | not counted | not counted |
| OS | 4.3 | 4.3 | 1.1 | 6.8 | 6.8 | 2.0 |

"Info sets updated" counts the updating player's own. Each player has 6 in
Kuhn and 144 in Leduc.

### 3.2 Kuhn, by states visited

| Algorithm | 10³ | 10⁴ | 10⁵ | 10⁶ | 10⁷ |
|---|---|---|---|---|---|
| Vanilla | 0.0687 | 0.0098 | 0.0008 | 0.0001 | 0.0000 |
| PCS | 0.0687 | 0.0098 | 0.0008 | 0.0001 | 0.0000 |
| CS | 0.1211 | 0.0331 | 0.0104 | 0.0033 | 0.0013 |
| ES | 0.1011 | 0.0294 | 0.0087 | 0.0028 | 0.0010 |
| OS | 0.2368 | 0.0869 | 0.0210 | 0.0073 | 0.0016 |

PCS gave the same value as vanilla for every seed.

### 3.3 Leduc, by states visited

| Algorithm | 10⁵ | 10⁶ | 10⁷ | 10⁸ | Lowest and highest seed at 10⁸ |
|---|---|---|---|---|---|
| Vanilla | 1.3047 | 0.1725 | 0.0214 | 0.0037 | one run |
| ES | 0.4274 | 0.0924 | 0.0270 | 0.0087 | 0.0072 to 0.0117 |
| CS | 0.8131 | 0.1605 | 0.0493 | 0.0144 | 0.0112 to 0.0198 |
| OS | 1.0359 | 0.3172 | 0.0806 | 0.0200 | 0.0162 to 0.0252 |
| PCS | 1.6840 | 0.4454 | 0.0869 | 0.0217 | 0.0170 to 0.0285 |

### 3.4 Leduc, by public states visited

ES is not in this table: pkcore's solver does not count public states.

| Algorithm | 10⁴ | 10⁵ | 10⁶ | 10⁷ |
|---|---|---|---|---|
| Vanilla | 0.4319 | 0.0451 | 0.0073 | 0.0012 |
| PCS | 0.8359 | 0.1625 | 0.0420 | 0.0104 |
| CS | 2.1406 | 0.8131 | 0.1605 | 0.0493 |
| OS | 2.3165 | 1.0359 | 0.3172 | 0.0806 |

### 3.5 What the numbers say

1. **The ladder is real.** On Leduc one walk enters 9,451, then 3,451, then
   91, then 21, then 7 states. The updating player's information sets go 144,
   54, 18, 2.
2. **Kuhn cannot show PCS.** It has no public card, so PCS and vanilla give
   the same bits. Leduc is the smallest game the family has where all four
   differ.
3. **On a small game, sampling wins early and vanilla wins late.** On Leduc ES
   leads up to 10⁶ states. By 10⁷ vanilla is ahead, and at 10⁸ it is more than
   twice as close as any sampled row. This does not contradict [2]. Their
   games were far larger: the first vanilla iteration on one of them touched
   142 million nodes.
4. **The cost unit decides where PCS stands.** Counted in states, PCS is last
   on Leduc. Counted in public states, PCS is four to five times closer than
   CS at every budget. Neither unit is the true cost. A vector walk pays about
   `n` per public state, for `n` private hands, where a walk state by state
   pays about `n²`. Leduc has 6 cards. Hold'em has 1,326 hands.
5. **Vanilla still beats PCS on Leduc in both units.** Leduc has three public
   ranks. Drawing one of three saves little and adds noise. PCS is made for
   games with many public outcomes and a number of private hands that can
   still be listed. § 3.7 tries a longer deck.
6. **Noise is visible.** At 10⁸ states the best and worst of ten seeds differ
   by 1.6 to 1.8 times for every sampled row.

### 3.6 Two things the crate got wrong first

Both are traps for the real solvers.

- **A walk must use one strategy throughout.** A walk meets one information
  set through several deals. If it reads regrets that it has just changed, the
  result is no longer CFR. pkcore's `Cfr` reads every strategy before the walk
  starts (`src/analysis/tabular/cfr.rs:158`).
- **A public outcome is not a chance branch.** pkcore's Leduc deals the public
  card card by card, four branches of 0.25 each
  (`src/games/leduc.rs:462-474`). Two of them can show the same rank. PCS must
  walk every branch that shows the drawn rank. Walking only the first one gave
  a solver that stopped improving near 0.47.

### 3.7 A longer deck

The question: does PCS pay off when the deck is longer?

The game is Leduc's rules with any number of ranks: two cards of each rank,
one public card, ante 1, bets 2 and 4, two bets a round. It was written in
the crate, because pkcore has no such game (EPIC-140 plans one). With 3 ranks
it has Leduc's sizes, and its vanilla walk gives pkcore's `LeducGame` number
to nine decimals. At 6 and 13 ranks the crate's vanilla walk and pkcore's
`Cfr` on the same game also agree to nine decimals. Five seeds at 6 ranks,
three at 13.

| Ranks | States | Public states | Info sets | Vanilla walk | PCS walk | CS walk |
|---|---|---|---|---|---|---|
| 3 | 9,451 | 241 | 288 | 9,451 | 3,451 | 91 |
| 6 | 100,981 | 466 | 1,116 | 100,981 | 18,481 | 91 |
| 13 | 1,179,751 | 991 | 5,148 | 1,179,751 | 99,751 | 91 |

A PCS walk enters 91 public states at every deck length.

**By states visited.**

| 6 ranks | 10⁶ | 10⁷ | 10⁸ | 10⁹ |
|---|---|---|---|---|
| Vanilla | 1.3276 | 0.1833 | 0.0218 | 0.0028 |
| ES | 0.1255 | 0.0308 | 0.0086 | 0.0027 |
| CS | 0.2489 | 0.0619 | 0.0164 | 0.0053 |
| OS | 0.3899 | 0.1249 | 0.0270 | 0.0071 |
| PCS | 1.1106 | 0.2341 | 0.0443 | 0.0119 |

| 13 ranks | 10⁷ | 10⁸ | 10⁹ |
|---|---|---|---|
| Vanilla | 1.3876 | 0.1717 | 0.0197 |
| ES | 0.0519 | 0.0143 | 0.0040 |
| CS | 0.1095 | 0.0280 | 0.0076 |
| OS | 0.2280 | 0.0512 | 0.0109 |
| PCS | 1.0784 | 0.2232 | 0.0481 |

**By public states visited.**

| 6 ranks | 10⁴ | 10⁵ | 10⁶ |
|---|---|---|---|
| Vanilla | 0.7587 | 0.0887 | 0.0111 |
| PCS | 0.7169 | 0.1364 | 0.0325 |
| CS | 2.1029 | 0.9300 | 0.2489 |
| OS | 2.2910 | 1.0503 | 0.3899 |

| 13 ranks | 10⁴ | 10⁵ | 10⁶ |
|---|---|---|---|
| Vanilla | 1.1751 | 0.1436 | 0.0164 |
| PCS | 1.0390 | 0.2045 | 0.0453 |
| CS | 2.2869 | 1.3816 | 0.4564 |
| OS | 2.3712 | 1.6349 | 0.5211 |

What the numbers say:

1. **A longer deck is what makes sampling pay.** With 3 ranks, vanilla leads
   from 10⁷ states. With 6, ES is level with vanilla at 10⁹. With 13, ES, CS
   and OS are all ahead of vanilla at 10⁹, ES by five times. The order of
   § 3.3 turns over.
2. **It does not make PCS pay, counted in states.** PCS is last at the
   largest budget for every deck length.
3. **Counted in public states, PCS pulls away from CS.** At 10⁶ public states
   it is 3.8, 7.7 and 10 times closer, for 3, 6 and 13 ranks.
4. **Vanilla still beats PCS in public states.** At 10⁶ public states PCS is
   5.8, 2.9 and 2.8 times further away. The gap narrows and does not close.
   PCS is ahead only at the smallest budget, 10⁴, with 6 and 13 ranks.
5. **Why.** One card of 13 ranks is still few public outcomes: a walk over
   all of them is 991 public states. PCS is a way not to walk every board.
   It pays when there are too many boards to walk, as with the 1,980 runouts
   of a hold'em flop (§ 4).
6. **An estimate, not a measurement.** Suppose a vector walk pays one unit
   per private card per player at each public state: 12, 24 and 52 units for
   3, 6 and 13 ranks. Then PCS at 10⁶ public states costs 1.2, 2.4 and 5.2 ×
   10⁷ units, and gives 0.042, 0.033 and 0.045. CS at that many states, read
   between its two nearest budgets, gives about 0.045, 0.037 and 0.041. On
   that model the two are level at every deck length. [3] found the same
   shape: CS ahead in its smallest game, PCS ahead in the larger ones.

So the hope that a longer deck shows PCS in front is not borne out, up to 13
ranks and one public card.

### 3.8 Measured again, with pkcore's own solvers

Measured 31 December 2026 with pkcore 0.29.0 (EPIC-141), default `LeducGame`.
The same budgets, seeds 1 to 10, and ε = 0.6.

**Kuhn, by states visited.** Every row is the same as § 3.2 to four decimals,
except ES at 10³: 0.1088 here, 0.1011 there.

**Leduc, by states visited.**

| Algorithm | 10⁵ | 10⁶ | 10⁷ | 10⁸ | Lowest and highest seed at 10⁸ |
|---|---|---|---|---|---|
| Vanilla | 1.3047 | 0.1725 | 0.0214 | 0.0037 | one run |
| ES | 0.4286 | 0.0924 | 0.0270 | 0.0087 | 0.0072 to 0.0117 |
| CS | 0.5702 | 0.1355 | 0.0373 | 0.0110 | 0.0089 to 0.0155 |
| OS | 1.0359 | 0.3172 | 0.0806 | 0.0200 | 0.0162 to 0.0252 |
| PCS | 1.6840 | 0.4454 | 0.0869 | 0.0226 | 0.0179 to 0.0264 |

**Leduc, by public states visited.** ES is in this table now.

| Algorithm | 10⁴ | 10⁵ | 10⁶ | 10⁷ |
|---|---|---|---|---|
| Vanilla | 0.4319 | 0.0451 | 0.0073 | 0.0012 |
| PCS | 0.8359 | 0.1625 | 0.0415 | 0.0120 |
| ES | 1.7584 | 0.4286 | 0.0924 | 0.0270 |
| CS | 1.8482 | 0.5702 | 0.1355 | 0.0373 |
| OS | 2.3165 | 1.0359 | 0.3172 | 0.0806 |

- **CS is better here, by more than the spread between seeds at 10⁵.** pkcore
  draws one public card per walk, whatever the betting before it. Likely: the
  crate drew one per betting line. With one card, a walk compares two bets on the
  same board, so there is less noise.
- So, counted in public states, PCS is about three times closer than CS, not four
  to five (§ 3.5, item 4). The order of the rows does not change.
- **The PCS rows differ a little at the largest budgets**, inside the spread
  between seeds. Likely: a rounding difference changes one draw, and every draw
  after it.

## 4. Toward real poker

The question behind this note: which of these matter beyond toy games?

| Variant | Where it has been used | Why |
|---|---|---|
| Vanilla, as a vector walk | Postflop solvers for one board | With the board fixed, every hand of both players fits in a vector, and every later card can be listed |
| CS | The abstracted limit hold'em solutions of [1] | Hands were grouped into 10 buckets a round, so one deal was cheap and still taught much |
| PCS | [3]: unabstracted small hold'em games, and larger abstractions | Many public cards, and private hands that can be listed |
| ES | *From memory:* the blueprint strategies of the large no-limit programs, with linear weighting | The cost of an iteration does not grow with the opponent's choices |
| OS | *From memory:* online search, and learning from play alone | It needs only one played hand |

What follows for this family:

- **pksolver EPIC-131 is the PCS walk with nothing drawn.** It plans one visit
  per node carrying a reach probability per hand, and showdowns by a sorted
  sweep with no `H²` loop
  ([EPIC-131](https://github.com/ImperialBower/pkcore/blob/main/docs/epics/EPIC-131_Vectorised_Engine.md),
  lines 20-26 and 95-97). That sweep is the terminal trick of § 2.5.
- **PCS is then one option on that engine: draw the turn and river in place of
  listing them.** A flop tree has 45 × 44 = 1,980 runouts
  ([EPIC-133](https://github.com/ImperialBower/pkcore/blob/main/docs/epics/EPIC-133_Isomorphism_and_Memory.md),
  line 15). Vanilla walks all of them each iteration. PCS walks one. Whether
  that is faster to a given exploitability is the question [3] answers for
  limit hold'em, and nobody has measured for pksolver.
- **Before the flop, listing is not possible** in any useful time, and some
  form of sampling or grouping is required.
- **The tabular solvers will not get there.** A table keyed by information set
  does not fit a thousand hands per node (pkcore EPIC-128, "What this EPIC
  explicitly does NOT do"). pkcore's `tabular` module teaches the walk.
  pksolver does the vector form.
- **No toy here shows PCS in front, and a longer deck alone does not make
  one** (§ 3.7). What the deck dial of pkcore EPIC-140 does show is the larger
  point: with 13 ranks every plain sampler passes vanilla. A toy with PCS in
  front probably needs more than one public card, which EPIC-140 defers, and
  the vector walk, which is EPIC-131.

## 5. Against ImperialBower code

Read at pkcore `657ca1c2` and pktoy-leduc `ac27007`.

- **Since pkcore 0.29.0 (EPIC-141), `analysis::tabular` has all five:**
  `chance_sampling.rs`, `public_chance_sampling.rs` and `outcome_sampling.rs` are
  new. At `657ca1c2` it had vanilla CFR (`cfr.rs`) and ES
  (`external_sampling.rs`) only. The next two items are what it lacked then.
- `ExtensiveGame::chance_outcomes` (`src/games/extensive.rs:157`) returns
  states and odds. It does not say whether a deal is public. PCS needs that,
  and needs to know which branches show the same public outcome (§ 3.6).
  `public_outcomes` says both, since 0.29.0.
- `TabularSolver::states_visited` (`src/analysis/tabular/mod.rs:114`) is the
  only cost counter at `657ca1c2`. `public_states_visited` is the second one,
  since 0.29.0.
- `ExternalSampling` adds to the average strategy at the other player's nodes
  (`src/analysis/tabular/external_sampling.rs:131-136`). CS and PCS walk every
  action of the updating player, so they add at the updating player's own
  nodes, weighted by that player's reach, as `Cfr` does
  (`src/analysis/tabular/cfr.rs:296-306`).
- pktoy-leduc's lesson 7 steps plain CFR and CFR+ (`src/math.rs:513-527`). Its
  EPIC-170 adds a page for the walks.

## 6. Open questions

1. Is there a toy on which PCS beats vanilla, or CS on a fair cost model? Not
   with one public card and up to 13 ranks (§ 3.7). Two public cards is the
   next thing to try.
2. Is the public-state count the right second unit, or should the solvers
   report hand-vector operations?
3. Does pksolver want a public chance sampling option? It would be a new EPIC,
   and the pksolver block is full.

## 7. References

Links were checked on 28 December 2026.

### Primary

- [1] Zinkevich, Johanson, Bowling, Piccione. "Regret Minimization in Games with Incomplete Information." NIPS 2007. [Abstract](https://proceedings.neurips.cc/paper/2007/hash/08d98638c6fcd194a4b1e6992063e944-Abstract.html) · [PDF](https://proceedings.neurips.cc/paper_files/paper/2007/file/08d98638c6fcd194a4b1e6992063e944-Paper.pdf). Vanilla CFR; chance sampling in its experiments.
- [2] Lanctot, Waugh, Zinkevich, Bowling. "Monte Carlo Sampling for Regret Minimization in Extensive Games." NIPS 2009. [Abstract](https://proceedings.neurips.cc/paper/2009/hash/00411460f7c92d2124a67ea0f4cb5f85-Abstract.html) · [PDF](https://proceedings.neurips.cc/paper_files/paper/2009/file/00411460f7c92d2124a67ea0f4cb5f85-Paper.pdf). The Monte Carlo frame; outcome sampling and external sampling.
- [3] Johanson, Bard, Lanctot, Gibson, Bowling. "Efficient Nash Equilibrium Approximation through Monte Carlo Counterfactual Regret Minimization." AAMAS 2012. [PDF](https://poker.cs.ualberta.ca/publications/AAMAS12-pcs.pdf). PCS, OPCS and SPCS; the vector walk and the `O(n)` terminal evaluation.

### Supporting (from memory, links unchecked)

- Johanson, Waugh, Bowling, Zinkevich. "Accelerating Best Response Calculation in Large Extensive Games." IJCAI 2011. The source [3] cites for the `O(n)` terminal evaluation.
- Lanctot. "Monte Carlo Sampling and Regret Minimization for Equilibrium Computation and Decision-Making in Large Extensive Form Games." PhD thesis, University of Alberta, 2013. The fullest account of outcome and external sampling.
- Brown, Sandholm. "Superhuman AI for multiplayer poker." *Science* 365, 2019. External sampling with linear weighting at scale.
- Neller, Lanctot. "An Introduction to Counterfactual Regret Minimization." 2013. Tutorial with Kuhn poker code.
