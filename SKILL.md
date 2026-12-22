---
name: scientific-multilevel-slides
description: >-
  Builds multi-level scientific Beamer talks: a concise main deck whose equations,
  solver blocks and figure regions are clickable and open deeper companion decks
  (level 1, level 2), with standalone PDFs, a single bundle PDF, and an offline or
  GitHub Pages web viewer, all link-checked and charter-linted. Use when the user
  wants to plan, build, extend, fix or publish a conference, seminar, thesis-defence
  or group-meeting presentation with drill-down detail, or works in a project that
  has a decks.json (also "soutenance", "présentation", "diapos", "Beamer"). Not for
  PowerPoint, reveal.js or a single flat deck without drill-down.
argument-hint: "[project-dir] [topic or source file]"
allowed-tools: Bash(make *)
---

# Scientific multi-level presentations

A main talk (level 0) that stands alone, plus companion decks that each answer one
question the audience may ask. Clicking the block a question is about opens its
companion; `↩` or Esc returns. Everything is generated from `decks.json`.

**Skill folder.** Scripts and references below are relative to this skill's folder:
`${CLAUDE_SKILL_DIR}` in Claude Code, otherwise the folder containing this SKILL.md.
Inside a scaffolded project, use the project's own `make` targets; the skill's scripts
are copied into it.

## 0. Which situation?

| Situation | Do |
|---|---|
| The working directory (or the path given) has a `decks.json` | **Resume**: read its `AGENTS.md` and `tracking/*.md`, then go to step 4 |
| The user wants a new talk | Steps 1 → 7 |
| A project built with an older version of this skill | `python3 ${CLAUDE_SKILL_DIR}/scripts/init_presentation.py --out DIR --upgrade` (refreshes theme, scripts, Makefile; never touches slides, `decks.json`, `tracking/`) |
| Only a question about the format or the rules | Answer from `references/`; no scaffold |

## 1. Brief

Ask what is missing; do not invent it. Audience, talk length, the one claim to leave
with, source material (paper `.tex`, thesis chapter, figures, data), the questions
this audience will ask, language, logos, deadline. The table in
[references/storyboard_method.md](references/storyboard_method.md) § 1 lists why each
matters.

## 2. Storyboard (gate: the user agrees before any TikZ)

Follow [references/storyboard_method.md](references/storyboard_method.md):
- level 0: one line per logical slide = a one-sentence claim + its fixed anchor
  (equation or figure) + overlay steps;
- companions: one per anticipated question, attached to the block that question is
  about; level 1 answers, level 2 justifies; 2–5 frames each;
- then write the matching `decks.json` (example: [examples/sample_decks.json](examples/sample_decks.json)).

Show the storyboard to the user and wait for agreement. From source material, take
equations verbatim and map their symbols onto one notation (charter Rule 5).

## 3. Scaffold

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/init_presentation.py --out DIR \
  --config decks.json --title "..." --author "..." [--logos LOGO_DIR]
cd DIR && make doctor && make all
```

- Without `--config` it creates a demo talk (4 decks, starter slides) — useful to show
  the format, not as a base for a real talk.
- It refuses a non-empty `DIR`. It writes `AGENTS.md` + `CLAUDE.md` (loaded
  automatically by agents in later sessions), `tracking/` (resume, scoping, progress,
  decisions, storyboard), `CHARTER.md`, the theme, scripts and Makefile.
- Put the agreed storyboard into `tracking/04_storyboard.md` and the notation into
  `tracking/01_scoping.md` § 2.
- `make doctor` picks a pdflatex that really works (a broken conda pdflatex first
  on PATH is common) and writes `.toolchain.mk`.

## 4. Author, one slide at a time

- Slides go in `<deck dir>/content.tex` only. Wrappers and `main.tex` are generated:
  after any change to `decks.json`, run `make sync` (validates the manifest, updates
  titles, reports orphan folders).
- Start each slide from a pattern in
  [references/patterns_cookbook.md](references/patterns_cookbook.md): step layout (§ 0,
  the default for a slide that explains something), spotlight overlays (§ 1), hotspots
  (§ 2), return icon (§ 3), two-solver diagram (§ 4), figure with a clickable region
  (§ 5), matplotlib style (§ 6).
- Hotspot: `\cornerJump{NODE}` + `\linkBox{deckId}{entry_label}{NODE}` right before
  `\end{tikzpicture}`. Companion frames carry `{\returnLink{parentDeck}{parentLabel}}`
  as second brace group.
- **Facts come from the source** (paper, thesis, code, data), read again before writing
  them; never from memory or from an older slide. When the method changes, search every
  deck for the old version (`grep -rn --include=content.tex "<symbol or word>" .`) and
  correct all levels in the same batch.
- Once the content is settled, `make fill SLIDE=<label>` then `make all`: the slide fills
  its width. `make margins` shows which slides leave unused space.
- Figures live in `<deck dir>/fig/` with paths relative to the deck folder.

## 5. Verify (gate before showing anything to the user)

```bash
make check            # links + deck tree + charter lint; errors fail
make png DECK=<id>    # png/<id>/p-NN.png and png/<id>/_sheet.png
```

1. `make check` passes. Each warning is fixed, or justified to the user.
2. Look at `png/<id>/_sheet.png` (the whole deck in one image), then open the pages
   that look wrong at full size. Look for overlaps, wrapped lines, text over figures,
   empty halves, a spotlight that does not read, and notation drift. `make check`
   cannot see these.
3. Only then show the slide (the PNG path) and ask for feedback.

## 6. Track (every batch of slides)

Update `tracking/02_progress.md` (slide status) and `tracking/03_decisions.md` (choices
made, patterns the user rejected, with the reason). A later session starts from these
files; anything not written there is lost after `/clear`.

## 7. Deliver and publish

| Need | File |
|---|---|
| Present live with clicks, any machine | `web/presentations.html` (one offline file) or `web/index.html` |
| Any PDF viewer, Overleaf, pdfpc, email | `pdf/main.pdf` (bundle: every deck, internal links) |
| Separate PDFs per level | `pdf/<dir>/<file>.pdf` — cross-file links need a desktop viewer that follows them (Okular, Evince, Acrobat); test before the talk |
| One public link | `make pages`, then `git push origin main gh-pages`; enable Pages on the `gh-pages` branch once |

Pushing publishes: ask the user before `git push`.

## The six rules (full text and how each is checked: [references/charter_rules.md](references/charter_rules.md))

1. ≤ 40 words per slide; equations and diagrams carry it; no prose cards.
2. Progressive spotlight: one fixed anchor, one red focus per overlay, the rest at opacity 0.22.
3. Couplings shown as flows: equations → solver blocks → state loop, updated variables in red.
4. ≈90 % black and grey + `FocusRed`; `Steel`/`Ochre` only on a two-solver diagram.
5. One symbol per quantity; scalars italic, vectors and matrices upright bold (house convention, recorded per project).
6. One language (English by default), literature terms, no code identifiers.

No "Level N" text or navigation buttons on slides: the block itself is the button.

## Commands (inside a project)

| Command | Does |
|---|---|
| `make doctor` | Check tools, choose pdflatex |
| `make sync` | Regenerate registry, `decks.mk`, wrappers, `main.tex` from `decks.json` |
| `make all` | Standalone PDFs + bundle + `make check` + web viewer |
| `make check` | Links, deck tree (each companion reachable and returning), charter lint |
| `make png DECK=id` | PNGs + contact sheet for visual review |
| `make margins [DECK=id]` | Free margins of every slide, in cm |
| `make fill SLIDE=label` | Rescale the two columns of a slide until it fills its width (`all` for every slide) |
| `make bundle` / `make web` / `make pages` | Single PDF / viewer / gh-pages branch |

## Traps

- `\alt<>` inside TikZ options → per-overlay `\def` macros (cookbook § 1).
- `\linkBox` inside a `scale=` or `zoom=` scope → misplaced hotspot; call it at the end of the picture.
- Frame labels must be unique across all decks (the bundle holds them all).
- `anchor=north west` goes **after** `below=... of X.south west`.
- The Contents page of the viewer is built from the frame labels, titles and `\returnLink`: a
  frame without a label is not listed.
- Independent decks compile in parallel: `make -j4 all`.
- Never edit a generated wrapper or `main.tex`; edit `content.tex` or `decks.json` and `make sync`.
