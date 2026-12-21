# Storyboard Method — deciding what goes at which level

The tooling makes drill-down easy; it does not decide what deserves a drill-down. This
method does. Its output is `tracking/04_storyboard.md`, written and agreed with the
user **before** any TikZ.

---

## 1. Brief (ask, do not guess)

| Question | Why it matters |
|---|---|
| Audience (session, jury, group meeting, lay public)? | Sets what level 0 may assume |
| Talk length in minutes? | Level 0 ≈ one logical slide per minute (overlays don't count) |
| The one claim the audience must leave with? | Every level-0 slide serves it or goes |
| Sources: paper `.tex`, thesis chapter, figures folder, code? | Content is extracted, not invented |
| Questions expected from this audience? | They become the companion decks |
| Language, logos, deadline? | `decks.json`, charter Rule 6 |

## 2. Level 0 — the talk that works without any click

Write one line per logical slide: **message** (one sentence, a claim, not a topic),
**anchor** (the equation or figure that stays fixed), **overlay steps** (2–3 at most).

Tests, each slide:
- Read only the messages, in order: they must tell the whole story.
- If a slide has no claim ("Numerical method"), merge it or make it claim something
  ("A fixed-point loop couples the two solvers").
- If the speaker would need to say "I won't go into details", that detail is a
  drill-down candidate, not slide content.

## 3. Drill-downs — one anticipated question each

A companion deck exists because someone may ask **one precise question** about **one
block** of a level-0 slide. Write it as the question:

| Clicked on | Question | Deck | Answer in one sentence |
|---|---|---|---|
| jump condition box | "Where does this jump condition come from?" | `formulation` (1) | Integrating the balance over a pillbox shrinking onto Σ |
| block solver | "How do you solve the saddle-point system?" | `coupling` (1) | Block preconditioner on the Schur complement |
| Schur complement | "Is the preconditioner spectrally equivalent?" | `derivation` (2) | Yes, bounds independent of h |

Rules:
- **Clickable = a block the audience can see.** The hotspot sits on the equation,
  solver block or figure region the question is about, never on a "more" button.
- **Level 1 answers the question; level 2 justifies the answer** (derivation, proof,
  parameter study, extra validation). Rarely deeper.
- A companion deck is short: 2–5 frames. Its first frame (`entry_label`) answers the
  question at once; the rest supports it.
- The answer sentence becomes the companion's first-frame message.
- No question, no deck. Material that answers nothing goes to the cut list.

## 4. Map onto `decks.json`

- One deck per question group; `parent_deck` / `parent_label` = the slide holding the
  clicked block; `entry_label` = the first frame of the companion.
- Labels: `s0_<topic>` in the talk, `s1_<topic>` / `s2_<topic>` in companions. They
  must be unique across all decks (the bundle `main.pdf` holds them all).
- `make sync` creates the folders and starter frames.

## 5. Order of work

1. Level 0 complete and reviewed as PNG before any companion deck: the talk must stand
   alone.
2. Then companions in the order of the most likely questions.
3. After each slide: `make check`, `make png DECK=<id>`, look, show the user, update
   `tracking/02_progress.md`.

## 6. Rehearsal check

- Time the talk on level 0 only; it must fit the slot with no click.
- Click every `↗` once in the web viewer (`web/index.html`) and come back with `↩` /
  Esc: `make check` proves the links exist, only a click shows that the destination
  answers the question.
