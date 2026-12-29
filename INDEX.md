# Index

Documents of the ImperialBower family that no single repository owns.

## Where a document lives

**A document lives in the repository whose commits can make it false.** If
commits in several repositories can, or its repository does not exist yet, it
lives here:

| Folder | Holds |
|---|---|
| `concepts/` | Plans and concepts that span repositories |
| `specs/` | Specs for repositories that do not exist yet. A spec moves out the day its repository is created |
| `reference/` | Notes and spike findings several repositories rely on |

A repository's own EPICs, design docs, backlog, changelog, `CLAUDE.md` and
`.okf/` stay in that repository, and so does anything citing its `path:line`.
That last rule wins over `specs/`: EPIC-130 to 139 (`pksolver`) and EPIC-50 to
53 (`pkgate`) plan repositories that do not exist yet, but they are written
against pkcore's source, so they stay in pkcore until those repositories exist.

## Adding a document

1. Keep its file name, so existing citations still resolve.
2. Open it with these lines, under the title:

   ```markdown
   - **Written:** 28 October 2026
   - **Read against:** pkcore `44b484e` (0.20.2)
   - **State:** Current | Planned | Findings | Superseded by `<file>`
   ```

3. Add a row for it below, with the name as a link.
4. Run `scripts/check-index.sh`.

This repository is public. Settle a document's *Publish* column before it is
committed, not after.

## Documents

### `concepts/`

| Document | About | Spans | Written | State | Publish |
|---|---|---|---|---|---|
| [`theory-book-concept.md`](concepts/theory-book-concept.md) | A page per toy game now, one checked book later | pktoy-kuhn, pktoy-leduc, bowery, bower, pkcore, the dev-playbook | 26 Dec 2026 | Current | Yes |
| [`pktoy-one-repo-concept.md`](concepts/pktoy-one-repo-concept.md) | The three toy-game pages in one repository with one site | pktoy-cycle, pktoy-kuhn, pktoy-leduc, pkcore, bower, bowery, the dev-playbook | 28 Dec 2026 | Planned | Yes |
| [`project-dante.md`](concepts/project-dante.md) | A code name; the details are private | None | 26 Dec 2026 | Placeholder | Name only |

### `specs/`

| Document | About | Spans | Written | State | Publish |
|---|---|---|---|---|---|
| [`pksolver-epics.md`](specs/pksolver-epics.md) | The solver block as first drafted | pksolver (not created), pkgto-web, pkcore | 28 Oct 2026 | Superseded by EPIC-130 to 139 in pkcore `docs/epics/` | Yes |
| [`pkgto-web-solver-roadmap.md`](specs/pkgto-web-solver-roadmap.md) | The roadmap the block above expands | pkgto-web, pkcore | 28 Oct 2026 | Expanded by the same EPICs | Yes |
| [`pktoy-move-plan.md`](specs/pktoy-move-plan.md) | The steps that move the three toy-game pages into one `pktoy` repository | pktoy (not created), pktoy-cycle, pktoy-kuhn, pktoy-leduc, pkcore, bower, bowery | 28 Dec 2026 | Planned | Yes |
| [`pkmine-spec.md`](specs/pkmine-spec.md) | A hand-history warehouse on pkcore | pkmine (not created), pkcore, pkdealer | 23 Oct 2026 | Planned | Yes |

### `reference/`

| Document | About | Used by | Written | State | Publish |
|---|---|---|---|---|---|
| [`cfr-variants-reference.md`](reference/cfr-variants-reference.md) | CFR, CFR+, Linear CFR and DCFR, with sources | pkcore, pksolver, pktoy-kuhn, pktoy-leduc | 24 Dec 2026 | Current | Yes |
| [`cfr-sampling-reference.md`](reference/cfr-sampling-reference.md) | Vanilla CFR, chance, outcome, external and public chance sampling, with sources and measurements on Kuhn and Leduc | pkcore, pksolver, pktoy-leduc, pktoy-kuhn | 28 Dec 2026 | Current | Yes |
| [`epic-numbering.md`](reference/epic-numbering.md) | Which repository owns which EPIC numbers, and the next free ones | Every repository with EPICs | 26 Dec 2026 | Current | Yes |
| [`hand-data-sources.md`](reference/hand-data-sources.md) | Open sources of real and generated hands | pkcore, pkmine | 19 Oct 2026 | Current, except the `phh` feature it describes is not on pkcore `main` | Yes |
| [`pkcore-on-arduino.md`](reference/pkcore-on-arduino.md) | Spike: pkcore does not fit on an Arduino; ckc-rs does, after three fixes | pkcore, ckc-rs | 26 Sep 2026 | Findings. The spike workspace was not pushed | Yes |
