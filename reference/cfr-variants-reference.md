# CFR variants: CFR, CFR+, Linear CFR, DCFR

- **Written:** 24 December 2026
- **Read against:** No repository; sources are papers
- **State:** Current

**Breakdown and references**
24 December 2026 · ImperialBower

Paper links under *Primary* were checked on this date. Update rules are written from the papers as recalled, not copied from them; check exact notation against the PDFs before encoding anything. *Supporting* references are cited from memory and their links were not checked.

---

## 1. Shared skeleton

Every variant runs the same loop at each infoset `I`:

1. **Strategy from regrets (regret matching):** `σ(I,a) = R⁺(I,a) / Σ R⁺(I,a')`, uniform if all regrets are ≤ 0.
2. **Traverse:** compute counterfactual values `v(I,a)` and `v(I) = Σ σ(I,a)·v(I,a)`.
3. **Accumulate regret:** `R(I,a) += v(I,a) − v(I)`.
4. **Accumulate average strategy:** `S(I,a) += w_t · π_i(I) · σ(I,a)`.

The variants differ only in how past regrets are discounted in step 3 and in the weight `w_t` in step 4.

In two-player zero-sum games, if both players' average regret is at most ε, the average strategies form a 2ε-Nash equilibrium. The average strategy is the output; the current strategy is not guaranteed to converge.

## 2. The four variants

| | Regret update | Average-strategy weight | Updates |
|---|---|---|---|
| **CFR** (2007) | Plain sum, negatives kept | Uniform (`w_t = 1`) | Simultaneous in the original |
| **CFR+** (2014) | Floor at zero: `R = max(R + r, 0)` | Linear (`w_t = t`) | Alternating |
| **Linear CFR** (2019) | Iteration `t`'s regret weighted by `t` | Linear (`w_t = t`) | Alternating |
| **DCFR** (2019) | Positive regrets × `t^α/(t^α+1)`, negative × `t^β/(t^β+1)` | Prior sum × `(t/(t+1))^γ` | Alternating |

### 2.1 CFR (vanilla)

Zinkevich et al. defined counterfactual regret and proved the decomposition the whole family rests on: minimizing counterfactual regret independently at each infoset minimizes overall regret, so self-play computes a Nash equilibrium. Average regret falls as O(1/√T).

### 2.2 CFR+

Tammelin's change is regret matching+: cumulative regret is clamped at zero, so an action that was bad for a long time can recover immediately instead of first paying off a large negative balance.

- Typically an order of magnitude or more faster than earlier variants.
- Same worst-case bound as CFR; empirically converges near 1/T.
- Many cumulative regrets sit at exactly zero, which helps compression. In CFR, negative regret grows without limit.
- The current strategy often nearly converges on its own; weighted averaging still improves it.
- The algorithm behind Cepheus (heads-up limit hold'em, 4800 CPUs for 68 days).

### 2.3 Linear CFR

Introduced in the same Brown and Sandholm paper as DCFR. Iteration `t` is weighted by `t`, so early, noisy iterations fade quickly. Equivalent to multiplying all accumulated regret and strategy sums by `t/(t+1)` after each iteration.

- Strong where some actions are very large mistakes.
- Unlike CFR+, tolerates sampling (MCCFR). Used for Pluribus-style blueprint training.

### 2.4 DCFR

Motivation: CFR+ does poorly in games where some actions are very costly mistakes, because one early blunder takes many iterations to wash out. DCFR generalises the discounting with three parameters.

- `α` discounts positive regret, `β` negative regret, `γ` the average strategy.
- Recommended setting: `α = 1.5, β = 0, γ = 2`. With `β = 0`, negative regrets are halved every iteration.
- Linear CFR is DCFR(1, 1, 1). CFR+ is the `α = ∞, β = −∞` limit.
- The recommended setting beat CFR+ in every game the authors tested.
- Does not combine well with sampling; use Linear CFR for MCCFR.

## 3. Against ImperialBower code

- pkcore's `CfrVariant` DCFR defaults (α 1.5, β 0, γ 2, post DEFECT_030) match the paper's recommendation.
- postflop-solver's γ = 3 plus the cumulative-strategy reset at powers of 4 is b-inary's own tuning, not from the paper. EPIC-131 keeps both as config; the Kuhn/Leduc convergence tests are the only authority for them.
- The `max |Δ| < 1e-4` parity test between pkcore and `pksolver-core` depends on both applying discounts at the same point in the alternating update. Burch et al. (below) covers why that ordering matters.

## 4. References

### Primary

- Zinkevich, Johanson, Bowling, Piccione. "Regret Minimization in Games with Incomplete Information." NIPS 2007. [Abstract](https://proceedings.neurips.cc/paper/2007/hash/08d98638c6fcd194a4b1e6992063e944-Abstract.html) · [PDF](https://proceedings.nips.cc/paper_files/paper/2007/file/08d98638c6fcd194a4b1e6992063e944-Paper.pdf) · [long version, TR07-14](https://era.library.ualberta.ca/files/vh53wx015/TR07-14.pdf)
- Tammelin. "Solving Large Imperfect Information Games Using CFR+." 2014. [arXiv:1407.5042](https://arxiv.org/abs/1407.5042)
- Tammelin, Burch, Johanson, Bowling. "Solving Heads-up Limit Texas Hold'em." IJCAI 2015. [PDF](https://www.cs.ualberta.ca/~games/poker/publications/2015-ijcai-cfrplus.pdf). CFR+ proofs and engineering detail.
- Brown, Sandholm. "Solving Imperfect-Information Games via Discounted Regret Minimization." AAAI 2019, pp. 1829–1836. [arXiv:1809.04040](https://arxiv.org/abs/1809.04040) · doi:10.1609/aaai.v33i01.33011829. Covers both Linear CFR and DCFR.

### Supporting (from memory, links unchecked)

- Hart, Mas-Colell. "A Simple Adaptive Procedure Leading to Correlated Equilibrium." *Econometrica* 68(5), 2000. Origin of regret matching.
- Bowling, Burch, Johanson, Tammelin. "Heads-up limit hold'em poker is solved." *Science* 347, 2015.
- Burch, Moravčík, Schmid. "Revisiting CFR+ and Alternating Updates." [arXiv:1810.11542](https://arxiv.org/abs/1810.11542)
- Lanctot, Waugh, Zinkevich, Bowling. "Monte Carlo Sampling for Regret Minimization in Extensive Games." NIPS 2009.
- Neller, Lanctot. "An Introduction to Counterfactual Regret Minimization." 2013. Tutorial with Kuhn poker code.
