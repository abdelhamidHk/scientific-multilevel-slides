# Scientific Multi-Level Presentation Charter (Format B + 6 Rules)

This charter defines the fixed visual, pedagogical, and typographic standard for
all presentations created with the `scientific-multilevel-slides` skill.

---

## Layout Standard — Format B (*Single White Bar*)

- **Header (`0.84 cm`, pure white, zero gray bands)**:
  - Left: optional compact lab/agency logos (configured in `decks.json`, works cleanly with 0, 1, 2, or more logos).
  - Center: bold *serif* title in pure black (`\rmfamily\large\bfseries`).
  - Right: optional university/institution logo.
  - Closed by a single thin neutral hairline (`LightRule`, `0.55pt`).
- **Title slides**:
  - Top-right: optional institution logo above a hairline rule.
  - Bottom-left: optional full partner logos.
  - Left main block: bold *serif* title (wrap hyphenated acronyms like `\mbox{PDE-ODE}` to prevent mid-acronym line breaks), muted subtitle, short red + gray accent rule, author, date.
  - Right visual: clean vector schematic summarizing the scientific problem.
- **Footer**:
  - Bottom-left: thin rule (`0.45pt`) + tiny italic numbered citations (`1: Author et al., Journal (Year)`).
  - Bottom-right: pure bold *serif* slide number (`3`).
- **Zero UI chrome on slides**:
  - **No `Level 0` / `Level 1` labels, no colored pills, no text navigation buttons** printed on slides.
  - **Drill down**: click **directly on the equation, solver, or diagram block** itself (`\linkBox`), signaled only by a tiny `1.5 mm` neutral gray `↗` corner chevron (`\cornerJump`) and a subtle hover outline in the browser.
  - **Return back**: discreet clickable **`↩`** icon tucked beside the bottom-right slide number on companion decks (`\returnLink`), plus `Esc` / `Backspace` and a floating `← Back` chip in the browser viewer.

---

## The 6 Fixed Rules

### Rule 1 — Radical Conciseness ($\le 30\text{--}40$ words / slide)
- Equations (*serif* math via `\usefonttheme[onlymath]{serif}`) and diagrams carry the slide.
- Use short 2–5 word labels (`in \Omega_1`, `on \Sigma`, `Iterative coupling`) — **never prose paragraphs**, **never grey bullet cards**, **never exclamation marks**.
- Detailed derivations belong in Level 1 / Level 2 companion decks.

### Rule 2 — Progressive Spotlight (1 fixed anchor, 1 active focus per step)
- Keep the exact same equation system or geometric schematic anchored across 2–3 consecutive Beamer overlays (the bottom-right slide number stays constant across steps of the same logical slide).
- Dim inactive background elements uniformly (`opacity = 0.20`–`0.26`) and spotlight **one single active element** at full contrast inside a crisp white box with a thin red frame (`FocusRed`) or attention arrow.

### Rule 3 — Visual Coupling & Algorithm Flows
- Show coupled solvers, workflows, or multi-physics architectures visually:
  - Group governing equations by sub-problem;
  - Draw curved arrows directly from each equation group to its solver block;
  - Show the outer time-step / iteration loop carrying the state vector, coloring **in red only the variables updated at each stage**;
  - Show block matrix / sparsity structure rather than bullet lists.

### Rule 4 — Strict Color Restraint (90% Black & Gray + 1 Focus Red)
- **Base (90% of slide)**: pure white canvas, black text and equations, soft neutral grays (`black!8`–`black!28`) for grids, secondary domains, and neutral frames. **Zero rainbow titles or decorative colored boxes.**
- **Focus Red (`#C81818`)**: reserved **exclusively** for the active spotlight focus, key interfaces/boundaries, updated state variables, and attention arrows.
- **Blue / Orange pair (sole exception)**: permitted **only** when separating two coupled sub-problems on a bi-solver architecture diagram (always on a pure white fill).

### Rule 5 — Minimal Unified Notation & Strict ISO 80000-2 Typography
- **Minimal symbol table**: define one unique symbol per physical quantity across all levels; eliminate redundant aliases.
- **Scalars**: **always italic, never bold** ($T, p, \rho, \varepsilon, V, A, d, \lambda, \mu, F, \alpha, \phi$).
  - *Watch out*: never place scalar math inside `{\bfseries ...}`, `\textbf{...}`, or TikZ `font=\small\bfseries`! Always write `{\bfseries Energy balance} ($T_1, T_2$)` and `font=\small` on scalar TikZ nodes.
- **Vectors & column states**: **always upright bold (`\mathbf{...}`), never italic** ($\mathbf{u}, \mathbf{n}, \mathbf{x}, \mathbf{d}, \mathbf{j}, \mathbf{F}, \mathbf{U}, \mathbf{f}, \mathbf{s}$).
- **Descriptive subscripts**: upright Roman (`\text{eff}`, `\text{corr}`, `\text{max}`).

### Rule 6 — 100% Scientific English & Literature Terminology
- All slide text, titles, diagram annotations, citations, and web-viewer labels must be in crisp academic **English**.
- **Zero source-code jargon**: never display internal variable names, solver flags, patch IDs, or subroutine names on slides (at any level). Always use established peer-reviewed literature terminology (e.g., *implicit Runge–Kutta integration*, *finite-volume flux reconstruction*, *Krylov subspace preconditioning*, *Robin boundary condition*).

---

## Pre-Publish Quality Gate Checklist

Before delivering or publishing any deck:
- [ ] `make all` succeeds with **0 `Overfull`/`Underfull` warnings** on edited decks.
- [ ] `scripts/check_links.py` reports **ALL LINKS VERIFIED OK (100%)**.
- [ ] Every edited slide rendered via `pdftoppm -png -r 140` and visually inspected for overlaps, line wraps, and margins.
- [ ] Zero bold scalars in figures or headings; all vectors upright bold `\mathbf{...}`.
- [ ] Zero `Level 0` / `Level 1` labels or code identifiers visible on slides.
