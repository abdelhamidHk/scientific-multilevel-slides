# Scientific Multi-Level Slides

[![License: MIT](https://img.shields.io/badge/License-MIT-black.svg)](./LICENSE)
[![LaTeX Beamer](https://img.shields.io/badge/LaTeX-Beamer%2016:9-1E5693.svg)](#prerequisites)
[![Web Viewer](https://img.shields.io/badge/Viewer-Vector%20SVG%20%2B%20Offline%20HTML-C81818.svg)](#publish-online-or-share-offline)

A **reusable AI Agent Skill** (compatible with Antigravity and agentic coding assistants) and **standalone LaTeX Beamer toolkit** for building publication-grade, **interactive multi-level scientific presentations** on any research topic.

Present a clean, uncluttered conference talk at **Level 0**, and whenever an audience member or collaborator asks for mathematical or algorithmic details, **click directly on any equation, solver block, or diagram** to drill down into standalone **Level 1** or **Level 2** companion decks — then press `Esc` / `Backspace` or click `↩` to return seamlessly.

---

## Key Features

- **Direct click-on-problem drill-down (zero UI clutter)**: no noisy `Level 0` / `Level 1` labels or text buttons on slides. Clickable problem blocks are marked only by a tiny `1.5 mm` neutral gray `↗` corner chevron (`\linkBox` + `\cornerJump`), and companion decks return via a discreet `↩` icon beside the slide number (`\returnLink`).
- **Modular multi-folder Beamer architecture**: each level compiles as a fast standalone PDF (`00_overview/`, `01_<topic>/`, `01_<topic>/02_<subtopic>/`) driven by a single `decks.json` manifest — never a slow 200-slide monolith.
- **Native PDF + Web SVG + Single-File Offline HTML**:
  - Cross-PDF `/GoToR` links verified 100% automatically via `mutool` (`scripts/check_links.py`).
  - Interactive vector-SVG web viewer (`web/index.html`) ready for **1-link GitHub Pages** hosting (`make pages`): white, no permanent buttons, and a one-screen **Contents** page (`M`) showing the tree of slides with previews and a word search.
  - Self-contained **single-file offline viewer** (`web/presentations.html`) using native browser gzip decompression — email one HTML file, zero server, works in Firefox / Chrome / Safari.
- **Locked Publication-Grade Visual Standard (Single White Bar layout + 6 Rules)**:
  1. **Radical conciseness** ($\le 30\text{--}40$ words/slide, large *serif* equations, zero prose cards).
  2. **Progressive spotlight** (2 to 4 short steps beside one figure, 1 fixed equation/figure anchor, inactive context dimmed, 1 red focus per step).
  3. **Visual coupling flows** (grouped equations $\to$ curved arrows $\to$ solver blocks $\to$ state loop with updated variables in red + block matrix).
  4. **Strict color restraint** (90% black & neutral gray + single focus red `#C81818`; blue/orange reserved solely for two-solver coupling diagrams).
  5. **Minimal unified notation** (scalars always italic and never bold; vectors upright bold `\mathbf{...}` as house convention, recorded per project).
  6. **100% scientific English & literature-only terminology** (zero source-code variable names or internal flags).
- **Slides that fill their width**: `make margins` measures the unused space of every slide; `make fill SLIDE=<label>` enlarges the figure and the text until the side margins are equal.
- **Zero-config or custom institutional logos**: clean *Single White Bar* header works with `0`, `1`, `2`, or more custom PNG logos configured in `decks.json`.
- **Built-in session tracking (`tracking/`)**: every scaffolded project includes structured Markdown sheets (`00_RESUME.md`, `01_scoping.md`, `02_progress.md`, `03_decisions.md`, `04_storyboard.md`) plus `AGENTS.md` / `CLAUDE.md` to lock notation, track slide-by-slide progress, record design decisions, and cleanly resume after clearing an AI session.

---

## Repository Structure

```text
scientific-multilevel-slides/
├── SKILL.md                        # Agent skill instructions & workflow
├── README.md                       # Documentation (this file)
├── LICENSE                         # MIT License
├── references/
│   ├── charter_rules.md            # Single White Bar layout + 6 rules, and how each is checked
│   ├── storyboard_method.md        # What goes at level 0 / 1 / 2: one question per companion deck
│   └── patterns_cookbook.md        # Beamer/TikZ patterns: spotlight, hotspots, figure regions, errors
├── resources/
│   ├── style_scientific.sty        # Beamer theme driven by decks.json
│   ├── viewer/                     # Web viewer page and its fonts (SIL Open Font License)
│   └── Makefile                    # Build pipeline copied into each project
├── examples/
│   └── sample_decks.json           # Example 3-level manifest with custom logos
├── tests/
│   └── smoke_test.py               # Scaffold + build + the guards that must fire (run after any change)
└── scripts/
    ├── init_presentation.py        # Scaffolder (refuses non-empty dirs) and --upgrade
    ├── sync_decks.py               # decks.json -> registry, decks.mk, wrappers, bundle main.tex
    ├── doctor.py                   # Finds a pdflatex that really compiles the theme
    ├── compile.py                  # pdflatex runner: reruns until stable, prints the real error
    ├── check_links.py              # GoToR / GoTo destinations + deck tree (reachable, returning)
    ├── lint_deck.py                # Charter lint: boxes, words, colours, labels, TikZ traps
    ├── render_png.py               # PNG per slide + contact sheet for visual review
    ├── fill_width.py               # Free margins; rescales the two columns of a slide to fill it
    ├── build_web.py                # web/index.html + offline presentations.html
    └── update_gh_pages.sh          # Publishes web/ to orphan gh-pages branch
```

---

## Prerequisites

Install standard TeX Live, MuPDF (`mutool`), Poppler (`pdftocairo`, `pdftoppm`), and Python 3:

- **Ubuntu / Debian**:
  ```bash
  sudo apt install texlive-latex-base texlive-latex-recommended texlive-latex-extra \
                   texlive-pictures texlive-fonts-recommended mupdf-tools poppler-utils python3 make
  ```
  Contact sheets and `make fill` also need `pip install pillow numpy`.
- **macOS (Homebrew)**:
  ```bash
  brew install --cask mactex-no-gui
  brew install mupdf-tools poppler python3
  ```

---

## Installation

### Option 1 — Install as an AI Agent Skill (Antigravity / `.agents/skills`)

Install **globally** (available in all your workspaces):

```bash
git clone https://github.com/abdelhamidHk/scientific-multilevel-slides.git \
  ~/.agents/skills/scientific-multilevel-slides
```

Or install **per-project** (version-controlled with your team):

```bash
git clone https://github.com/abdelhamidHk/scientific-multilevel-slides.git \
  .agents/skills/scientific-multilevel-slides
```

Once installed, simply ask your agent:
> *"Create a multi-level scientific presentation on [your topic] using `scientific-multilevel-slides`."*

### Option 2 — Install for Claude Code (`~/.claude/skills`)

Claude Code reads skills from `~/.claude/skills/<name>/SKILL.md` (all projects) or
`.claude/skills/<name>/` (one project). Clone once and link it, so Antigravity and
Claude Code share the same copy:

```bash
git clone https://github.com/abdelhamidHk/scientific-multilevel-slides.git \
  ~/.agents/skills/scientific-multilevel-slides
ln -s ~/.agents/skills/scientific-multilevel-slides ~/.claude/skills/scientific-multilevel-slides
```

Then either ask in plain words (*"build a multi-level talk on …"*, the description
triggers the skill) or call it directly:

```text
/scientific-multilevel-slides ~/talks/defence thesis chapter 3
```

Each scaffolded project gets an `AGENTS.md` and a `CLAUDE.md` (`@AGENTS.md`), so a new
session in that folder loads the resume protocol without any pasted prompt.

### Option 3 — Use Standalone via CLI (No AI Agent Required)

Clone anywhere and run the scaffolder directly:

```bash
git clone https://github.com/abdelhamidHk/scientific-multilevel-slides.git
python3 scientific-multilevel-slides/scripts/init_presentation.py --out my-talk
cd my-talk
make doctor && make all
```

To bring an existing project up to the current theme, scripts and Makefile (slides,
`decks.json` and `tracking/` are never touched):

```bash
python3 scientific-multilevel-slides/scripts/init_presentation.py --out my-talk --upgrade
```

To scaffold with your own manifest and institutional logos:

```bash
python3 scientific-multilevel-slides/scripts/init_presentation.py \
  --out my-talk \
  --config path/to/decks.json \
  --logos path/to/logo_pngs/
```

---

## Usage & Workflow

### 1. Configure Decks & Logos in `decks.json`

Edit `decks.json` to define your presentation metadata, optional logos, and arbitrarily deep deck hierarchy (see [examples/sample_decks.json](./examples/sample_decks.json)):

```json
{
  "title": "Your Presentation Title",
  "subtitle": "Concise Technical Subtitle",
  "author": "Your Name",
  "date": "December 2026",
  "short_title": "Short Browser Title",
  "download_filename": "my_presentations.html",
  "lang": "en",
  "logos": {
    "left_banner": ["common/logos/lab.png", "common/logos/agency.png"],
    "left_title": ["common/logos/lab_full.png", "common/logos/agency.png"],
    "right": "common/logos/university.png"
  },
  "decks": [
    {
      "id": "overview",
      "level": 0,
      "dir": "00_overview",
      "file": "00_overview",
      "title": "Conference Overview"
    },
    {
      "id": "method",
      "level": 1,
      "dir": "01_method",
      "file": "01_method",
      "title": "Numerical Method",
      "parent_deck": "overview",
      "parent_label": "s0_equations",
      "entry_label": "s1_method"
    }
  ]
}
```

Whenever you add, remove, or rename decks in `decks.json`, regenerate the LaTeX link registry and Makefile targets:

```bash
make sync
```

*(Leave `"logos"` empty or omit logo files to use a clean logo-free white header.)*

### 2. Author Slides with Direct Click-on-Problem Links

Make any TikZ equation box, solver block, or diagram directly clickable without adding text buttons:

```latex
% Inside a tikzpicture (outside scaled scopes):
\cornerJump{MYBOX}
\linkBox{method}{s1_method}{MYBOX}
```

On companion decks, add the discreet bottom-right `↩` return icon beside the slide number:

```latex
\begin{frame}[label=s1_method]{Discrete Formulation}
                              {\returnLink{overview}{s0_equations}}
  ...
\end{frame}
```

See [references/patterns_cookbook.md](./references/patterns_cookbook.md) for full progressive spotlight, coupling architecture, and ISO math patterns.

### 3. Build & Verify

```bash
make all
```

This automatically:
1. Compiles every standalone PDF into `pdf/<dir>/<file>.pdf`, rerunning pdflatex until references settle.
2. Compiles the bundle `pdf/main.pdf`: every deck in one PDF with internal links (works in any PDF viewer, on Overleaf and in pdfpc).
3. Runs `make check`: every `/GoToR` and `/GoTo` destination, the deck tree (each companion deck reachable from its parent and linking back), and the charter lint (Overfull boxes, word budget, colours, code-like text, TikZ traps).
4. Generates `web/index.html` (folder vector SVGs) and `web/presentations.html` (1-file offline viewer).

Decks are independent: `make -j4 all` compiles them in parallel.

For visual review, `make png DECK=<id>` writes one PNG per slide and a contact sheet
`png/<id>/_sheet.png`. `make margins` lists the free margins of every slide and `make fill
SLIDE=<label>` makes a two-column slide fill its width.

### 4. Track Progress Across Sessions (`tracking/`)

Each scaffolded repository includes a `tracking/` folder so you can clear your AI chat context anytime and resume cleanly:
- `tracking/00_RESUME.md`: ready-to-paste handoff prompt and build commands.
- `tracking/01_scoping.md`: audience and length, unified notation registry, and multi-level deck map.
- `tracking/04_storyboard.md`: one-sentence message per level-0 slide and the question each companion deck answers.
- `tracking/02_progress.md`: slide-by-slide verification status across all decks.
- `tracking/03_decisions.md`: settled choices, rejected patterns, and verified LaTeX/TikZ guardrails.

### 5. Publish Online or Share Offline

- **Offline (email / USB)**: send `web/presentations.html` — opens directly in Firefox, Chrome, or Safari with full vector sharpness and interactive click-to-drill-down.
- **1-link GitHub Pages**:
  ```bash
  make pages
  git push origin main gh-pages
  ```
  Then enable **Settings → Pages → Deploy from a branch → `gh-pages` / `(root)`** once on GitHub.

### Keyboard Controls in the Web Viewer

| Key / Action | Behavior |
|---|---|
| `←` / `→` or `Space` | Previous / next slide (including progressive spotlight steps) |
| Click any block (`↗`) | Drill down directly into the linked companion presentation |
| `Esc` / `Backspace` / `↩` / `← Back` / browser Back | Return to the exact previous slide in navigation history |
| Swipe left / right | Next / previous slide on a tablet or phone |
| `M` | Contents: every main slide with the slides it opens; type a word to find a slide, `↑` `↓` to choose, `Enter` to open |
| Pointer near the bottom | Show the bar (contents, return, previous, next, full screen) |
| `F` | Toggle fullscreen mode |

---

## License

Released under the [MIT License](./LICENSE). The two fonts in `resources/viewer/` are subsets of
the Computer Modern Unicode fonts, under the [SIL Open Font License](./resources/viewer/FONT-LICENSE.txt).
