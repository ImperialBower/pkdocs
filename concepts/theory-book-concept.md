# The theory pages, and later the theory book

- **Written:** 26 December 2026 (concept 0.4)
- **Read against:** pkkuhn-web `64c4b2d`, pkleduc-web `eea9582`, pkcore `3cec841` (0.26.1), bowery `0400b2b`, bower `8c73f57`, folkengine/.claude `859ddb3`
- **State:** Current. §§ 0, 4, 7 and 9 updated 27 December 2026 for pktoy-kuhn `dc91d17` (0.4.0), pkcore `7140b631` (0.27.1), pktoy-leduc `61645a0` (0.3.0), folkengine/.claude `23b2c19` and pktoy-cycle `bb94341` (0.1.0). § 0 noted 28 December 2026: the pages move into one repository, see `pktoy-one-repo-concept.md`. Done the same day: `pktoy` 0.7.0. §§ 0 and 4 updated 31 December 2026 for the Leduc methods page (`pktoy` 0.7.3, `08fd05d`)

**Game theory for non-mathematicians: a page per toy game now, one checked book later**
Concept doc 0.4 · 26 December 2026 · ImperialBower

Read from source at: pkkuhn-web `64c4b2d` (0.3.1), pkleduc-web `eea9582`
(0.2.0), pkcore `3cec841` (0.26.1), bowery `0400b2b` (0.4.0), bower `8c73f57`
(0.3.0), folkengine/.claude `859ddb3`. bower was built and run against a
test book for EPIC-32 and EPIC-33; everything else is from reading.

**Cited from other repositories:**
[`EPIC-111_Views.md`](https://github.com/ImperialBower/bowery/blob/main/docs/EPIC-111_Views.md)
is in bowery.
[`EPIC_Playbook_Page_Stack.md`](https://github.com/folkengine/.claude/blob/main/docs/EPIC_Playbook_Page_Stack.md)
is in folkengine/.claude. EPIC-31, EPIC-32 and
EPIC-33 are bower's, in `bower/docs/`.

---

## 0. The idea

pkkuhn-web and pkleduc-web teach the game and show the answer: a strategy
grid, and exploitability falling. When this was written the algorithm itself
was still a "Train" button, and a reader never saw a regret. Both now have a
math page that shows them (§ 0, The Kuhn math page and The Leduc math page).

The aim is to take a non-mathematician from "why randomize?" to
counterfactual regret, in a theoretical way, with every idea backed by a
graphic the reader can move.

It happens in two stages. This was decided on 25 December 2026, after the
book-first plan below had been drawn up.

> **Changed 28 December 2026.** The pages were moved into one repository,
> [`pktoy`](https://github.com/ImperialBower/pktoy), with one site,
> <https://imperialbower.github.io/pktoy/>: [`pktoy-one-repo-concept.md`](pktoy-one-repo-concept.md).
> Its § 8 says what changes in § 7 here. "Each in its own repository" below
> is the plan as it was. A page below that is named `pktoy-<game>` was moved to
> `games/<game>` and `www/<game>` there, and its old address redirects.

**Stage 1, now: a page per toy game, each in its own repository, named
`pktoy-<game>`.** "Toy game" is the literature's term for a game small
enough to solve exactly and inspect by hand. The game is the key, not the
algorithm, because one page teaches several ideas. Two things keep the
repositories from drifting apart:

- **A common playbook.** A `/dev-playbook` stack for a Rust-to-wasm page:
  the same commands, the same gate, the same browser proof in every page
  repo, and an update flow that reports where one has drifted.
  `EPIC_Playbook_Page_Stack.md`.
- **Widgets in bowery.** The pictures every page draws (cards, bars, then
  the grid and the chart) live in the bowery repository as views: data in,
  SVG out. `EPIC-111_Views.md`.

**Stage 2, later: one book.** The pages' prose becomes chapters, their
views become the book's figures, and the pages themselves become the
book's labs. §§ 1, 5 and 8 describe that stage. bower already embeds and
checks bowery, so stage 1's views arrive in the book with little new work.

### The pages

| In `pktoy` | Game | Teaches | State |
|---|---|---|---|
| `cycle` | The three-card cycle | Regret matching | Live since 27 December 2026: a game against three opponents, and five lessons. Left: a reader who knows no maths. EPIC-160 |
| `kuhn` | Kuhn | Best response, equilibrium, trees, CFR | Exists; was pkkuhn-web. Its math page steps CFR and shows regrets, current and average strategy. To add: feel regret yourself (§ 6) |
| `leduc` | Leduc | Scale, solver variants | Exists; was pkleduc-web. Its math page steps CFR and CFR+ and shows regrets. Its [methods page](https://imperialbower.github.io/pktoy/leduc/methods.html), added 29 December 2026, has a section each for CFR, CFR+, DCFR, Fictitious Play and external sampling. To add: the algorithm race, exploit the half-trained bot (§ 6). Planned 28 December 2026: EPIC-170, one more page, on what each sampling method plays in one walk, with the race; it waits for pkcore EPIC-141 |
| `clairvoyance` | The clairvoyance game | Why bluff | New |

The other games of § 3 get folders as they are wanted. Three piles is
either a game of its own or a second mode of the cycle; not decided.

### Where the teaching games live

Decided 27 December 2026: a game that exists only to teach starts inside the
repository of the page that uses it. The three-card cycle goes in
`pktoy-cycle`. Kuhn and Leduc stay in pkcore.

The game is a module of its own, with its own Rust tests. It uses pkcore, and
nothing from the page or from `wasm-bindgen`, so that it can move out
unchanged. When a second page or the book needs it, it moves to a shared
library. Two others were weighed: a library from the start (`pktoy-games`),
which adds a release step while the lessons still change, and pkcore, whose
public API would fill with games that no poker program needs.

Checked the same day with a throwaway crate on pkcore 0.27.1 from crates.io: a
game written outside pkcore runs on `Cfr`, `ExternalSampling`, `BestResponse`
and `ProfileValue`, and builds for wasm.

**The cycle needs unequal wins.** With every win worth 1, equal thirds is both
where CFR starts and the answer, so every regret stays at 0 and the page has
nothing to show. When J's win over K is worth 2, the first step gives regrets
of 1/3, 0 and -1/3, and the average goes to 1/4 J, 1/2 Q, 1/4 K. The bigger
prize is J's, but the card to play more is Q, which beats J.

The playbook stack keeps a technical key (`rust-page`), since nothing in
it is about poker.

### The Kuhn math page

Added 27 December 2026. `pktoy-kuhn` 0.4.0 has a second page,
[`math.html`](https://imperialbower.github.io/pktoy/kuhn/math.html), with seven
short lessons. Its plan is
[`EPIC-WEB-05`](https://github.com/ImperialBower/pktoy/blob/main/docs/EPIC-WEB-05_Learn_The_Math.md).
It covers much of chapters 2 to 8 of the ladder (§ 3), using Kuhn alone: what a
bluff costs, indifference, the equilibrium family, best response, information
sets, and CFR one step at a time.

It was built before the page stack and before bowery's views, so it draws its
own pictures and keeps its prose in the HTML. Habits 2 and 4 of § 2 are still
owed there. The order of work in § 7 does not change.

### The Leduc math page

Added 27 December 2026. `pktoy-leduc` 0.3.0 has the same kind of page,
[`math.html`](https://imperialbower.github.io/pktoy/leduc/math.html), also with
seven lessons: size, the public card, the price of a call, mixing, the value of
the game, leaks, and CFR beside CFR+. It has no EPIC. Like Kuhn's, it draws its
own pictures and keeps its prose in the HTML.

### The rename

Decided 26 December 2026: rename both now, while little links to them.

**State, 26 December 2026: done.** Both are renamed on GitHub and inside the
repositories (`pktoy-kuhn` `7393c5c`, `pktoy-leduc` `243eb06`). pkcore
(`74d04b4`) and bower's Kuhn link (`310ba2f`) follow. Both Pages sites answer
at the new addresses; the old Kuhn address returns 404. The rest of this
document uses the old names where it cites the commits it read.

The list below is the plan as it was written, kept as a record.
What the rename touches, found by searching pkkuhn-web, pkleduc-web,
pkcore, bower and bowery at the commits above. Other repositories were not
searched.

Inside each repository:

- `Cargo.toml`: `name` and `repository` (lines 2 and 8 in both).
- The crate name sets the wasm file names, so the imports change too:
  `./pkg/pkkuhn_web.js` (`pkkuhn-web/www/index.html:848`),
  `./pkg/pkleduc_web.js` (`pkleduc-web/www/index.html:552`,
  `www/worker.js:6`).
- The footer links (`pkkuhn-web/www/index.html:839-843`,
  `pkleduc-web/www/index.html:543-547`).
- `README.md`: the title, pkleduc-web's "Play it" link (`:6`), and each
  one's link to the other (`pkkuhn-web/README.md:5`,
  `pkleduc-web/README.md:18`).
- `package.json`'s name; both lockfiles regenerate.
- pkkuhn-web: `docs/demo-evaluation.md`.
- pkleduc-web: the storage key `'pkleduc-web:rules-seen'`
  (`www/index.html:559`). Changing it shows the rules panel once more to a
  returning visitor. Leaving it is harmless.

On GitHub: the repository redirects; the Pages address moves to
`/pktoy-kuhn/` and `/pktoy-leduc/`, and the old address is not redirected.

Outside:

- **pkcore's `audit-release` skill** finds downstream repositories by
  name: the table (`.claude/skills/audit-release/SKILL.md:34-35`), the
  per-repo list (`:108`) and the report rows (`:227-228`). This is the one
  that would silently stop auditing them.
- pkcore `.okf/ecosystem/downstream-repos.md:20-21`, `.huxley:13`,
  `docs/BACKLOG.md:107` (consumer pins), and a comment in
  `.github/workflows/basic.yaml:225`.
- **bower's *Rust for Failures*** links to the live Kuhn page:
  `books/rust4failures/src/prelude/ch00c-why_rust.md:96`. The link breaks.
- pkcore's `CHANGELOG.md`, release audits and `ROADMAP.md` name them in
  history. Leave those: they record what was true.
- This project's EPIC-31, `EPIC_Playbook_Page_Stack.md` and EPIC-111 cite
  the old names at the commits they read.

## 1. Why it is a different form of book

| | A Bower book today | The theory book |
|---|---|---|
| The book is the source of truth for | a git repository | its figures and numbers |
| Checked by | a compiler, step by step | pkcore, by running the solver at build time |
| A false claim | fails the build, with chapter and line | the same |
| The reader goes from the page to | the code at a tag | the lab, opened in that state |
| An exercise is | a failing test to turn green | a prediction the figure answers |

Kept from Bower: three targets from one source, KaTeX math, checked blocks
that are live in HTML and a still SVG in print, parts, back matter, editions.

Dropped: replay, steps, tags, line-linked footers, `bower-follow`, the
scrubber.

## 2. Design rules

1. **The graphic is the formula.** Every equation is a live readout of the
   picture beside it. Hover a term and its part of the picture lights up;
   drag something and the numbers in the equation change.
2. **Notation comes last.** The reader manipulates the thing first, then
   learns its symbol as a name for what they already did.
3. **One new idea per chapter**, opened with a prediction before the reveal.
4. **The lab is a composition.** A lab page is the chapter elements on one
   page sharing one state, so the book cannot fall behind the lab. This is
   a stage 2 rule.

### Four habits for stage 1

They are what make the later consolidation a move and not a rewrite. The
page stack states all four as rules in each page's `CLAUDE.md`; it adds the
views and the test fixture once they exist.

1. **One shim shape.** Every page asks its solver the same few things:
   step, the regrets at an information set, the current and average
   strategy, exploitability. pkcore's generic `Cfr<G>` offers them.
2. **Pictures come from bowery's views.** A page does not draw its own
   card or bar.
3. **Tests name parts, not selectors** (EPIC-31).
4. **Prose lives in markdown beside the page**, so it can become a chapter.

## 3. The ladder

Every game in the book is a card game. Each is the same three things: what
is dealt, who sees which cards, and what you may do. A chapter changes one
of them. "Information set" then has one plain definition throughout: the
cards you can see plus the actions so far.

| # | Chapter | Idea | Game |
|---|---|---|---|
| 1 | Why randomize? | Mixed strategies, expected value | Red or Black, then the three-card cycle |
| 2 | Why bluff? | The bet size sets how often to bluff and how often to call | The clairvoyance game |
| 3 | Best response | What a perfect opponent wins from you: exploitability | Kuhn (α slider) |
| 4 | Equilibrium | Neither side can improve; the value of the game | Kuhn |
| 5 | Regret matching | Self-play with no tree | The three-card cycle, then three piles |
| 6 | Trees and information sets | What you cannot see | Open Kuhn, then Kuhn |
| 7 | Counterfactual value | Reach probabilities; CFR as regret matching at every information set | Kuhn |
| 8 | Convergence | Current versus average strategy; the bound behind the curve | Kuhn, then big Kuhn |
| 9 | Other things to hide | Hidden moves, not a hidden deal; what your own card says about theirs | Goofspiel, the claiming game |
| 10 | Scaling up | You cannot inspect every cell; CFR+, DCFR, sampling | Leduc |
| 11 | Beyond | Grouping similar hands; real cards; where the guarantees stop | Rhode Island hold'em, push-or-fold hold'em, three-player Kuhn; hand-off to pksolver |

The regret-matching chapter (5) is the first to write: it is self-contained
and everything after it rests on it.

### The games

| Game | As cards | From | Teaches | In pkcore |
|---|---|---|---|---|
| Red or Black | Each plays one card face down; a colour match wins for one player, a mismatch for the other | Matching pennies | You must randomize | No |
| The three-card cycle | Each holds J, Q, K and plays one face down. Q beats J, K beats Q, J beats K | Rock-paper-scissors | Regret matching | No |
| Three piles | Each deals their A to 5 face down into three piles; more piles won wins | Colonel Blotto | Regret matching over a bigger choice | No |
| The clairvoyance game | One player knows whether they hold the best hand; one bet | The AKQ game, *The Mathematics of Poker* | Why bluff; indifference | No |
| Open Kuhn | Kuhn with both cards face up | (the contrast for tic-tac-toe) | Working backwards solves it, and bluffing disappears | No |
| Kuhn | Three cards, one each, one bet | Kuhn 1951 | Trees, information sets, CFR | Yes, `KuhnGame` |
| Big Kuhn | Kuhn with a longer deck | Von Neumann poker | Thresholds: bet the top, bluff the bottom, check the middle | No |
| Goofspiel | Each bids face-down cards from their own suit for a prize card | Goofspiel | Both move at once | No |
| The claiming game | One card each; raise a claim about the cards in play, or call | Liar's Dice | Hidden information without betting; blockers, because cards are not replaced | No |
| Leduc | Six cards, two rounds, one public card | Southey et al. 2005 | Scale; solver variants | Yes, `LeducGame` |
| Rhode Island hold'em | Three rounds, a full deck, one hole card | Shi and Littman | Grouping similar hands | No |
| Push-or-fold hold'em | Heads-up hold'em, all in or fold | — | Real cards; the answer is a 13×13 grid | No |
| Three-player Kuhn | Kuhn with a third seat and a fourth card | — | The two-player guarantees no longer hold | No, and the trait is two-player (§ 9 question 9) |

Dropped: phantom tic-tac-toe. It has no natural card form, and Goofspiel
teaches the same thing.

Three re-skins are the same game with cards (Red or Black, the three-card
cycle, three piles). Three change the game a little, on purpose: big Kuhn
makes the thresholds ranks, the claiming game adds blockers, and open Kuhn
differs from Kuhn in exactly one thing.

These are from the standard literature and were not re-checked when this
was written. No sizes are given because none was computed.

## 4. What exists

| Piece | Where | State |
|---|---|---|
| Generic solver | pkcore `analysis::tabular::Cfr<G: ExtensiveGame>`; `KuhnGame` and `LeducGame` both implement the trait | Landed. pktoy-leduc and pktoy-kuhn's math page use it; pktoy-kuhn's trainer still uses the older `KuhnCfr` |
| Per-information-set internals | `Cfr::table()` → `InfoNode::regret()`, `strategy_sum()`, `current_strategy()`, `average_strategy()` | Landed. Both math pages show them (lesson 7) |
| Best response | `BestResponse::value`, `::strategy`, `::nash_gap` | Landed. pktoy-kuhn's math page shows the gap and the best reply; pktoy-leduc's shows the gap |
| Worth of a strategy, and of each action | `ProfileValue::of`, `::actions` | Landed in pkcore 0.27.0. Both math pages use it |
| Other solvers | `FictitiousPlay`, `ExternalSampling`, `Convergence` | Landed. `pktoy`'s Leduc methods page uses the first two; no app uses `Convergence` |
| Games beyond Kuhn and Leduc (§ 3) | — | Absent from pkcore. Each needs an `ExtensiveGame` implementation and then gets every solver and the best-response check. A move both players make at once is two turns where the second does not see the first |
| One game with dials | pkcore EPIC-140, The Solvability Ladder: `LadderGame` (ranks, copies, board card, raise cap, bet sizes) | Planned 24 Dec 2026, nothing built. Its Kuhn and Leduc rungs must match `KuhnGame` and `LeducGame`; a ranks dial is what big Kuhn needs. The two ladders should point at each other. Measured 28 Dec 2026 in a throwaway crate: on Leduc with 13 ranks, external, chance and outcome sampling all pass vanilla CFR at 10⁹ states, and with 3 ranks vanilla leads from 10⁷ states on, so a ranks dial from the Leduc rung is also what the algorithm race of § 6 needs ([`cfr-sampling-reference.md`](../reference/cfr-sampling-reference.md) § 3.7) |
| Checked live block | bower EPIC-21, the `bowery` block | Shipped 25 Oct 2026. The kernel never sees the block |
| Math in three targets | bower `DESIGN_Math.md`: `mdbook-katex`, `$…$` | Applied to `rust4failures`. Nothing fails the build on bad math |
| Reader input | bower EPIC-25, the REPL control | Shipped; binds its transcript to a step |
| A drawing crate for the poker books | bower EPIC-18 spike, recommendation M7 | Spike closed. bowery EPIC-111 (`bowery-views`) is that crate; Planned |
| A playbook for a page repo | `/dev-playbook`, the `rust-page` stack | Built 27 December 2026 (`23b2c19`). Its first real repository is `pktoy-cycle`, live the same day. Still to come: the lab fixture (EPIC-31) and the widget pin (EPIC-111). `EPIC_Playbook_Page_Stack.md` |
| The two page repos as playbook repos | pkkuhn-web, pkleduc-web | Neither has `ayce`, the seven phases, a security scan or `.tool-versions`. They differ in lint, Rust tests in CI, Playwright version and what CI builds |
| The size of the table engine | bowery 0.4.0's wasm | 1,296,985 bytes. A page that shows a chart should not load it; hence a separate views module |
| Checked numbers in prose | bower EPIC-23, Sage | Planned, nothing built, Sage not installed |
| A book with no repo | `bower.toml`'s `repos` is `#[serde(default)]`; back matter has "This book has no steps" | Measured 25 Dec: `publish` to HTML and epub works, with a checked `bowery` block; `plan`, `verify`, `build`, `status` and `push` exit 1, "no repo matched". See EPIC-32 |
| Site publishing | `site_branch` lives under `[repos.X]` | A book with no repo has nowhere for `bower push` to send its site |

## 5. Parity with the current trainers

The requirement: the book has the same interactivity as the two web games.
The proof: the two repos' Playwright specs (182 tests, about 2,300 lines)
pass against the book's lab pages. See EPIC-31.

**Kuhn (pkkuhn-web)**

- Play either seat against the equilibrium AI: cards, pot, history, score.
- The α slider (0 to 1/3) changes the AI and every display live.
- The AI's probabilities for the action it just took; a hint after you act.
- The 12-row strategy table, which highlights the row for the current decision.
- The CFR panel: presets, Run, Step, learned versus Nash, exploitability.
- Fits a 320 px phone.

**Leduc (pkleduc-web)**

- Play either seat against Random, Beats Random or the Trained opponent.
- Train, pause, continue and reset in a worker; the page plays while it learns.
- The exploitability chart names the point under the pointer; snapshots are saved.
- The strategy grid (16 blocks of 18 cells) with public-card and round-one
  pickers; it follows the hand and marks your cell.
- Hints from the most trained strategy; the rules panel takes its numbers
  from pkcore.

**The hard requirement: a shared session.** The apps' interactivity is shared
state across panels. The slider moves the table, the hint and the AI
together; training produces an opponent you then play; the grid follows the
hand in play. Bowery tables are independent of each other. The theory
elements need several elements on one page naming the same game state. This
is new design and the main risk.

In stage 1 it does not arise. A view only draws what it is given, so each
page's own script holds the state and feeds every view. The shared session
is a stage 2 question.

## 6. What the book adds beyond parity

1. **Open one information set.** Cumulative regret per action, the
   regret-matching step, current and average strategy; step one iteration
   and watch the bars move.
2. **Current versus average strategy** over time, and where a Kuhn run lands
   on α.
3. **Feel regret yourself.** After each hand, what the other action would
   have earned.
4. **Algorithm race.** Vanilla, CFR+, DCFR, external sampling and fictitious
   play on one log-log chart (Leduc).
5. **Exploit the half-trained bot.** The best response overlaid on the grid.
6. **Predict, then reveal.**

## 7. Work, in order

### Stage 1 — pages

First, and independent of the rest: **the rename** (§ 0, The rename). Done.

1. **The page stack** in `/dev-playbook`, extracted from the two page
   repos. `EPIC_Playbook_Page_Stack.md`. Built 27 December 2026, except the
   parts that wait for 2 and 3.
2. **The first views** in bowery: `bowery-views`, with cards and bars.
   `EPIC-111_Views.md`.
3. **The lab fixture**, so tests name parts. `EPIC-31_Lab_Specs.md`. It can
   start in pkleduc-web before 1 and 2 are done; the stack then ships it.
4. **The cycle**: a new page repo scaffolded from 1 (it was `pktoy-cycle`), with the three-card
   cycle in it as an `ExtensiveGame` (§ 0, Where the teaching games live).
   Live since 27 December 2026. It draws its own pictures until 2 exists.
5. **Leduc, then Kuhn, brought under the stack.** Done 28 December 2026, by
   moving both into `pktoy`. Left: Kuhn's trainer moves to the
   generic `Cfr<KuhnGame>`; its math page already uses it.
6. **The next views**: the strategy grid and the convergence chart. Then
   the Kuhn and Leduc pages take § 6's additions and stop drawing their own.
7. **`clairvoyance`** in `pktoy`, the why-bluff page.

### Stage 2 — the book

8. **Spike: a book with no repo.** `EPIC-32_SPIKE_Plain_Book.md`. Measured
   already: `publish` works, five commands do not.
9. **Spike: formula links.** `EPIC-33_SPIKE_Formula_Links.md`. Measured
   already: a typed KaTeX tag needs `trust = true`, fails silently without
   it and reaches the epub as raw TeX; a macro per term survives pandoc.
   This one also serves *Rust for Failures* (§ 8), so it need not wait.
10. **A bower block for views**: YAML names the view and its data; bower
    checks it and prints the still.
11. **Checked numbers in prose** with pkcore as the checker.
12. **The shared session**, and the labs as compositions.

## 8. The same ideas in *Rust for Failures*

One goal of *Rust for Failures* is to combine the code and the math. It has
a repository, so EPIC-32 does not apply to it. The rest carries over, with
code as a third thing a formula can point at.

| Idea | Theory book | *Rust for Failures* |
|---|---|---|
| A term points at something | Its part of a figure | Its part of a figure, and the lines of code that compute it (a named region at a step's tag) |
| A number is checked | pkcore runs the solver at build time | The step's own code prints it (`output="run"`, EPIC-11) |
| The reader changes an input | The figure | The figure, and the REPL control (EPIC-25) |
| A formula that did not typeset | Fails the build | Fails the build |

Where it lands first: the Cards chapter (`1stPerspective/ch02-cards.md`),
which already prints 52! and the combination formula with 2,598,960 typed
by hand.

Found while checking, at bower `8c73f57`:
`books/rust4failures/src/FOOTNOTES.md:187` holds `\fraext{2 598 960}`. The
build exits 0 and the page shows the formula's source. EPIC-33's typeset
check would catch it.

## 9. Open questions

1. A mode of Bower or a sibling tool? Leaning mode: the hard parts live in
   Bower's publish and render code, not the replay kernel.
2. Where does a repo-less book's site go?
3. Does the REPL control get a step-free form, or does this book not use it?
4. Is there a second track that builds a tiny CFR step by step, for
   programmers? That track would want a repo.
5. Does pktoy-kuhn's trainer move to the generic `Cfr<KuhnGame>` before or during the
   port?
6. The book's name. Settled: page repositories are `pktoy-<game>`, and the
   views crate is `bowery-views`.
7. Which of the added games get a page, and which only a figure in
   another page?
8. Where do the games that are not poker live? Settled: in the page's own
   repository, until something else needs them (§ 0, Where the teaching games
   live).
9. Three-player Kuhn does not fit pkcore's `ExtensiveGame` as it stands:
   the trait is documented as two-player zero-sum and `payoff` returns
   `[f64; 2]` (`src/games/extensive.rs:50`, `:225`, at `3cec841`). Widen the
   trait, or teach that chapter with a figure and no solver?
10. One versioned pin of bowery's views in every page repo: who bumps it,
    and how often? The playbook's update flow can; the cadence is open.
