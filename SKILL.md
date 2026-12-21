---
name: scientific-multilevel-slides
description: >-
  Create publication-grade, interactive multi-level scientific Beamer
  presentations on any research topic with direct click-on-problem drill-down
  (Overview -> Level 1 -> Level 2), progressive spotlight overlays, modular
  per-deck PDFs, and a 1-link GitHub Pages / offline single-file HTML SVG
  viewer. Use when the user asks to build, scaffold, redesign, or publish a
  multi-level scientific, conference, seminar, or thesis presentation.
---

# Scientific Multi-Level Presentations

Build modular, publication-grade Beamer presentation suites where a clean main
conference deck links directly from equations, solver blocks, or figures into
standalone deeper companion decks (Levels 1, 2, ...), verified with zero broken
links and published as both standalone PDFs and an interactive browser viewer.

## Core Design Standard (Mandatory)

Read [references/charter_rules.md](./references/charter_rules.md) before authoring
slides. Every slide across all levels must obey **Format B (*Single White Bar*)**
and the **6 fixed rules**:

1. **Radical conciseness** ($\le 30\text{--}40$ words/slide, large *serif* equations, short 2–5 word labels, zero prose walls or grey bullet cards).
2. **Progressive spotlight** (1 fixed equation/figure anchor across 2–3 overlays; inactive context dimmed to `opacity=0.22`; 1 active focus highlighted in red).
3. **Direct visual coupling flows** (grouped equations $\to$ curved arrows $\to$ solver blocks $\to$ state loop with updated variables in red + block matrix).
4. **Strict color restraint** (90% black & neutral gray + single focus red `#C81818`; Blue/Orange pair allowed **only** on a two-solver coupling architecture diagram).
5. **Minimal unified notation & ISO 80000-2 typography** (one symbol per physical quantity; **scalars always italic and never bold**; **vectors always upright bold `\mathbf{...}` and never italic**).
6. **100% scientific English & literature terminology** (zero source-code identifiers, internal flags, or jargon anywhere on slides).

**Navigation UX**: Never print `Level 0` / `Level 1` labels or text buttons on
slides. Make each problem/solver/equation block directly clickable via
`\linkBox{deck}{label}{node}` + a tiny `1.5 mm` neutral gray `↗` corner chevron
(`\cornerJump{node}`). Companion decks return via a discreet `↩` icon beside the
slide number (`\returnLink{parentDeck}{parentLabel}`), plus `Esc` / `Backspace` /
floating `← Back` in the web viewer.

## Workflow

### 1. Gather Scope & Configure `decks.json`
Confirm with the user (or infer from workspace):
- Presentation title, subtitle, author, date.
- Optional institutional logos (`left_banner`, `left_title`, `right` PNGs — works cleanly with 0, 1, 2, or more logos).
- Multi-level deck hierarchy (`00_overview`, `01_<topic>`, `01_<topic>/02_<subtopic>`).

### 2. Scaffold a New Presentation Project
Run the portable initializer from this skill's `scripts/` folder:

```bash
python3 <skill_dir>/scripts/init_presentation.py --out <target_dir>
```

Or pass a custom manifest:

```bash
python3 <skill_dir>/scripts/init_presentation.py --out <target_dir> --config path/to/decks.json
```

This creates `decks.json`, `CHARTER.md`, `common/style_scientific.sty`,
`common/decks_registry.tex`, `Makefile`, `decks.mk`, `main.tex`, all standalone
deck folders, `tracking/` (`00_RESUME.md`, `01_scoping.md`, `02_progress.md`,
`03_decisions.md`), and `scripts/` (`sync_decks.py`, `check_links.py`,
`build_web.py`, `update_gh_pages.sh`).

### 3. Add or Rename Decks
Edit `decks.json` and regenerate the LaTeX registry and Makefile rules:

```bash
python3 scripts/sync_decks.py
```

### 4. Author Slides Using Proven Patterns
Consult [references/patterns_cookbook.md](./references/patterns_cookbook.md) for
copy-paste Beamer/TikZ templates covering progressive spotlight overlays,
unscaled `\linkBox` hotspots, two-solver coupling diagrams, and geometric anchors.
Iterate **slide by slide** with the user.

### 5. Build, Verify, and Visually Inspect (Mandatory Gate)
Run the full pipeline inside `<target_dir>`:

```bash
make all
```

`make all` compiles every standalone deck PDF + `main.pdf`, runs
`scripts/check_links.py` (verifying 100% of cross-PDF `/GoToR` and internal
`/GoTo` named destinations via `mutool`), and runs `scripts/build_web.py` to
generate:
- `web/index.html` + `web/slides/<deck>/pXX.svg` (for web / GitHub Pages hosting)
- `web/presentations.html` (single-file offline interactive SVG viewer)

Before presenting slides to the user, verify ALL four checks:
1. **Zero LaTeX `Overfull`/`Underfull` or error warnings** on newly edited decks.
2. **100% link verification pass** from `scripts/check_links.py`.
3. **Visual inspection**: render modified PDFs to PNG (`pdftoppm -png -r 140`) and inspect rendered images to catch line wraps, overlaps, or bold scalars.
4. **Charter audit**: verify color restraint, ISO scalar/vector typography, and zero code jargon.

### 6. Maintain Session Continuity (`tracking/`)
Every scaffolded project includes a `tracking/` folder so long-running slide
iterations survive `/clear` or fresh conversations with zero lost context:
- `tracking/00_RESUME.md` — 1-line resume prompt, key paths, and build commands.
- `tracking/01_scoping.md` — locked charter rules, unified ISO 80000-2 notation table, and deck map.
- `tracking/02_progress.md` — deck-by-deck and slide-by-slide status tracker.
- `tracking/03_decisions.md` — chronological decision log, rejected patterns, and LaTeX/TikZ guardrails.

At the start of a resumed session, read `tracking/*.md` first. After completing
any slide batch or design decision, update `tracking/02_progress.md` and
`tracking/03_decisions.md` before committing.

### 7. Publish to GitHub Pages (Optional)
To publish a 1-link browser version on GitHub Pages (`gh-pages` orphan branch):

```bash
make pages
git push origin main gh-pages
```

Enable **Settings → Pages → Deploy from a branch → `gh-pages` / `(root)`** once on GitHub.

## Bundled Resources
- Charter & formatting spec: [references/charter_rules.md](./references/charter_rules.md)
- Beamer/TikZ slide patterns: [references/patterns_cookbook.md](./references/patterns_cookbook.md)
- Generic Beamer theme: [resources/style_scientific.sty](./resources/style_scientific.sty)
- Project scaffolder: [scripts/init_presentation.py](./scripts/init_presentation.py)
- Manifest sync helper: [scripts/sync_decks.py](./scripts/sync_decks.py)
- PDF link verifier: [scripts/check_links.py](./scripts/check_links.py)
- Web SVG viewer builder: [scripts/build_web.py](./scripts/build_web.py)
- GitHub Pages updater: [scripts/update_gh_pages.sh](./scripts/update_gh_pages.sh)
