# Presentation Charter — Single White Bar layout + 6 rules

The fixed visual, pedagogical and typographic standard of every deck built with
`scientific-multilevel-slides`. A project may depart from a rule only by recording the
departure and its reason in `tracking/03_decisions.md`.

Each rule says how it is checked: **[lint]** = `make check` fails or warns,
**[look]** = only visible on the rendered PNG, so it must be looked at.

---

## Layout — Single White Bar

- **Header (0.84 cm, pure white)**: optional lab/agency logos left, bold serif frame
  title centred in black, optional institution logo right, closed by one thin hairline
  (`LightRule`, 0.55 pt). Logos are set in `decks.json` (0, 1, 2 or more).
- **Title slides**: institution logo top-right above a hairline; partner logos
  bottom-left; bold serif title (wrap hyphenated acronyms: `\mbox{PDE-ODE}`), muted
  subtitle, short red + grey accent rule, author, date; a vector schematic of the
  problem on the right.
- **Footer**: thin rule + tiny italic numbered citations bottom-left
  (`\slideCite{1: Author et al., Journal (Year)}`), both starting at the page edge; bold
  serif slide number in the bottom-right corner.
- **Width** **[`make margins`]**: the body fills the slide, with the same side margins on
  every slide (0.55 cm). Enlarge the figure before adding anything; `make fill
  SLIDE=<label>` does it. No empty half, no text shrunk in a corner.
- **No navigation chrome on slides** **[lint]**: no "Level 0 / Level 1" text, no
  coloured pills, no text buttons. Drill-down = click on the block itself
  (`\linkBox`), signalled by a 1.5 mm grey `↗` (`\cornerJump`). Return = the small
  `↩` beside the slide number (`\returnLink`), plus Esc / Backspace / browser Back
  in the web viewer. The viewer follows the same charter: white, ink, one red; its bar
  shows only when the pointer is near the bottom; Contents (`M`) fits on one screen.

---

## The 6 rules

### Rule 1 — Radical conciseness (≤ 40 words per slide) **[lint: word count]**
- Equations and diagrams carry the slide. Equations at `\normalsize` or larger.
- Labels of 2–5 words (`in \Omega_1`, `on \Sigma`, `Iterative coupling`). No prose
  paragraphs, no grey bullet cards, no exclamation marks.
- Anything longer is a companion deck (see `storyboard_method.md`).

### Rule 2 — Progressive spotlight (one anchor, one focus per step) **[look]**
- Keep the same equation system or schematic fixed across 2–3 overlays of one frame
  (the slide number stays constant across them).
- Dim inactive elements to `opacity=0.22`; show one active element at full contrast,
  framed in `FocusRed` or pointed at by a red arrow.
- A slide that explains something: 2 to 4 numbered steps, **one idea per step**, a figure
  beside them that shows the same step (`patterns_cookbook.md` § 0). Only the result of the
  slide is framed.
- Overlay values go through per-overlay macros, never `\alt<>` inside TikZ options
  **[lint]** (`patterns_cookbook.md` § 1).

### Rule 3 — Visual coupling and algorithm flows **[look]**
- Group governing equations by sub-problem; draw curved arrows from each group to its
  solver block; show the outer loop carrying the state, with **only the variables
  updated at that stage in red**; show block-matrix structure rather than bullets.

- Figures are true, not decorative: exact geometry (a normal is perpendicular, a point
  said to be on a line is on it), every arrow and symbol defined on the slide or its
  parent, one figure per slide.

### Rule 4 — Colour restraint (≈90 % black and grey + one focus red) **[lint: named colours]**
- Base: white canvas, black text and equations, greys `black!8`–`black!28` for grids,
  secondary domains and neutral frames.
- `FocusRed` (`#C81818`) only for the active focus, key interfaces, updated state
  variables and attention arrows.
- `Steel` (blue) / `Ochre` (orange): only to tell two coupled sub-problems apart on a
  two-solver architecture diagram, always on white.

### Rule 5 — One notation, consistent typography **[look]**
- One symbol per physical quantity across all decks; the registry is
  `tracking/01_scoping.md` § 2.
- **Scalars**: italic, never bold (`T, p, \rho, \varepsilon`).
- **Vectors, matrices, column states**: upright bold `\mathbf{u}`, `\mathbf{A}`.
  This is a house convention common in computational-physics journals; ISO 80000-2
  itself sets vectors in bold *italic* (`\boldsymbol{u}`). Pick one per project and
  record it in `tracking/01_scoping.md`.
- Descriptive subscripts upright: `\text{eff}`, `\text{max}`.
- How a scalar becomes bold here: only through `\mathbf`, `\boldsymbol` or
  `\boldmath`. `\bfseries`, `\textbf` and `font=\bfseries` do **not** embolden math
  in this theme (serif math font, normal math version), so bold headings around
  `$T_1$` are safe.

### Rule 6 — One language, literature terminology **[lint: code-like text]**
- One language per presentation, English by default (record another choice in
  `tracking/01_scoping.md`).
- No source-code identifiers, solver flags, subroutine names or `\texttt` on slides, at
  any level. Use the established terms (*implicit Runge–Kutta integration*,
  *finite-volume flux reconstruction*, *Krylov subspace preconditioning*).

---

## Quality gate before showing or publishing a deck

| Check | How |
|---|---|
| Compiles, references settled | `make all` (reruns pdflatex until stable) |
| No Overfull box, unique labels, no `\alt<>` in TikZ options, no `\linkBox` in a scaled scope, no "Level N" text | `make check` (errors) |
| Every link resolves, every companion deck reachable and returning | `make check` |
| Word budget, named colours, code-like text, missing `\returnLink` | `make check` (warnings: fix or justify) |
| Unused width | `make margins`, `make fill SLIDE=<label>` |
| Facts still true (method, equation, parameter changed since?) | compare with the source; search every deck for the old version |
| Overlaps, wraps, margins, spotlight reads, notation | `make png DECK=<id>`, look at `png/<id>/_sheet.png`, then the suspect pages |
