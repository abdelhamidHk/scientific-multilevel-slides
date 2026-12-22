# Beamer & TikZ Patterns Cookbook

Copy-paste patterns that implement the charter with no layout shift, exact PDF
hotspots and clean SVG export. All of them compile with the bundled theme.

0. Step layout: figure beside 2 to 4 short steps (default)
1. Progressive spotlight without layout shift
2. Click-on-problem hotspots (`\linkBox` + `\cornerJump`)
3. Return icon on companion decks (`\returnLink`)
4. Two-solver coupling architecture
5. Figure with a clickable region
6. Matplotlib figures that match the slides
7. Notation hygiene
8. Compile errors and what they mean

---

## 0. Step Layout: Figure Beside 2 to 4 Short Steps (Default)

One idea per step, written large; the figure lights the same step; only the result is
framed. `\spotlights{A,B,C}` creates one overlay per step, in that order.

```latex
\begin{frame}[label=s1_flux]{Flux Between Two Cells}
                            {\returnLink{overview}{s0_method}}
  \spotlights{A,B}
  \begin{tikzpicture}[remember picture, overlay]
    \begin{scope}[shift={($(current page.west)+(0.60cm, -1.00cm)$)}]      % figure
      \draw[black!85, line width=1pt] (0,0) rectangle (5.6,2.8) (2.8,0) -- (2.8,2.8);
      \begin{scope}[opacity=\stepOp{A}]
        \fill (1.4,1.4) circle (2.5pt) node[above=2pt] {$\phi_a$};
        \fill (4.2,1.4) circle (2.5pt) node[above=2pt] {$\phi_b$};
      \end{scope}
      \draw[-{Stealth[length=6pt]}, FocusRed, line width=1.4pt, opacity=\stepOp{B}]
        (2.1,0.7) -- (3.5,0.7) node[right=1pt] {$F$};
    \end{scope}
    \begin{scope}[shift={($(current page.west)+(7.60cm, 0.00cm)$)}]       % steps
      \stepText{A}{(0,2.60)}{7.4cm}{1. One value per cell}{%
        {\small $\phi_a$, $\phi_b$: averages over each cell}}
      \stepText{B}{(0,0.60)}{7.4cm}{2. Flux through the common face}{}
      \stepBox{B}{FLUX}{(0,0.05)}{$\displaystyle F = \lambda A\,\frac{\phi_a-\phi_b}{\Delta x}$}
    \end{scope}
    \cornerJump{FLUX}
    \linkBox{derivation}{s2_flux}{FLUX}                                    % outside the scopes
  \end{tikzpicture}
\end{frame}
```

| Macro | Role |
|---|---|
| `\spotlights{A,B,C}` / `\spotlight{B}` | one overlay per step / light one step by hand |
| `\stepOp{B}`, `\stepCol{B}` | opacity and colour of step B, for the figure |
| `\stepText{B}{(x,y)}{width}{title}{body}` | title and content of a step |
| `\stepBox{B}{NODE}{(x,y)}{math}` | the framed result; `NODE` can be a hotspot |
| `\hotZone{NODE}{(x1,y1)}{(x2,y2)}` | invisible rectangle around several elements, for `\linkBox` |
| `zoom=1.2` on a scope | enlarges the drawing and its labels (`scale=` leaves the labels small) |

Place the two columns roughly, then run `make fill SLIDE=s1_flux`: it measures what is
printed and sets the positions and `zoom=` so that both columns fill the slide. Comments
inside the frame: `% fill_width: skip`, or `% fill_width: top=1.75` when an equation spans
the full width above y = 1.75 cm. Run it again after a change of content.

---

## 1. Progressive Spotlight Without Layout Shift

For a slide that is not in steps (one block kept, one block lit).

**Never** put `\alt<2>{...}{...}` directly inside TikZ key values (`opacity=`,
`draw=`, `line width=`), because PGF cannot expand `\alt`. Instead, define plain
TeX macros per overlay at the top of the frame:

```latex
\begin{frame}[label=s0_equations]{Governing Equations \& Jump Conditions}
  \only<1>{\def\opVol{1.0}\def\opFocus{1.0}\def\colFocus{black!30}\def\lwFocus{0.6pt}}
  \only<2>{\def\opVol{0.22}\def\opFocus{1.0}\def\colFocus{FocusRed}\def\lwFocus{1.25pt}}

  \begin{tikzpicture}[remember picture, overlay]
    \begin{scope}[shift={($(current page.west)+(0.55cm, -0.25cm)$)}]
      \begin{scope}[opacity=\opVol]
        \node[anchor=north west, draw=black!28, line width=0.6pt, fill=white,
              inner xsep=8pt, inner ysep=9pt, text width=9.4cm, align=left] (EQ1) at (0, 2.55) {%
          $\partial_t \phi + \nabla\!\cdot\!(\mathbf{u}\phi) = \nabla\!\cdot\!(D\nabla\phi)$
        };
      \end{scope}

      \begin{scope}[opacity=\opFocus]
        \node[draw=\colFocus, line width=\lwFocus, fill=white,
              inner xsep=8pt, inner ysep=9pt, text width=9.4cm, align=left,
              below=0.30cm of EQ1.south west, anchor=north west] (EQ2) {%
          $(\mathbf{F}^+ - \mathbf{F}^-)\!\cdot\!\mathbf{n} = \dot{\omega}_\Sigma$
        };
      \end{scope}
    \end{scope}

    % Direct click hotspot (always OUTSIDE shifted/scaled scopes)
    \cornerJump{EQ2}
    \linkBox{equations}{s1_jump}{EQ2}
  \end{tikzpicture}
  \slideCite{1: Author et al., Journal (Year)}
\end{frame}
```

**TikZ `positioning` rule**: put `anchor=north west` **after**
`below=0.30cm of EQ1.south west`, otherwise `below=` resets the anchor to `north` and
shifts the box left.

---

## 2. Click-on-Problem Hotspots (`\linkBox` + `\cornerJump`)

`\linkBox{deckId}{labelId}{nodeName}` measures the bounding rectangle of any TikZ node
(or of `\node[fit={(A) (B)}, inner sep=0pt] (GROUP) {};`) and covers the whole block
with an invisible link: a `/GoToR` link in a standalone deck, an internal link in the
bundle `main.pdf`.

- Call `\linkBox` **outside** any `scale=` or `zoom=` scope, right before `\end{tikzpicture}`, so
  the rectangle is in page units (`make check` flags a `\linkBox` inside a scaled
  scope).
- Wrap overlay-specific hotspots in `\only<k>{...}` so dimmed boxes are not clickable.
- `\cornerJump{nodeName}` puts the 1.5 mm grey `↗` in the top-right corner. For a
  borderless block, write `\;\,\jumpGlyph` inline after its heading instead.
- The target `labelId` of a companion deck is its `entry_label` in `decks.json`.

---

## 3. Companion Deck Return Icon (`\returnLink`)

On every companion content frame, pass `\returnLink{parentDeck}{parentLabel}` as the
Beamer **frame subtitle** (second brace group of `\begin{frame}`):

```latex
\begin{frame}[label=s1_method]{Discrete Formulation}
                              {\returnLink{overview}{s0_method}}
  ...
\end{frame}
```

The theme places a small clickable `↩` beside the slide number. On main-talk frames,
omit the second brace group.

---

## 4. Two-Solver Coupling Architecture (Rules 3 & 4)

The only place where `Steel` (blue) and `Ochre` (orange) appear next to black, grey and
`FocusRed`. The starter slide `s0_coupling` of a fresh scaffold is the full example.

- Top-left: two white framed sub-problem boxes (`draw=Steel`, `draw=Ochre`).
- Curved arrows (`to[out=-8, in=180]`) from each equation box to its rounded solver
  block on the right.
- Right column: state `(u^n, p^n, \phi^n)` → Solver 1 → intermediate state with **only
  the updated variables in `FocusRed`** → Solver 2 → final state → red feedback loop
  for predictor–corrector or fixed-point iterations.
- Optional step 2: dim the architecture (`opacity=0.26`), keep the intermediate state
  at full opacity, and point a red spotlight box at it.

---

## 5. Figure With a Clickable Region

Most scientific slides are figures. Make a region of a plot (a contact phase, a
boundary layer, an outlier) the door to its companion deck. Coordinates of the region
are fractions of the **whole image** (axes margins included): `(0,0)` lower-left,
`(1,1)` upper-right.

```latex
\begin{frame}[label=s0_figure]{Rebound Dynamics}
  \begin{tikzpicture}[remember picture, overlay]
    \node[anchor=center, inner sep=0pt] (FIG) at ([xshift=-2.2cm, yshift=-0.3cm]current page.center)
      {\includegraphics[width=8.6cm]{fig/rebound.pdf}};
    \begin{scope}[shift={(FIG.south west)},
                  x={($(FIG.south east)-(FIG.south west)$)},
                  y={($(FIG.north west)-(FIG.south west)$)}]
      \node[fit={(0.13,0.30) (0.42,0.97)}, inner sep=0pt, draw=FocusRed, line width=1pt] (ZOOM) {};
    \end{scope}
    \node[anchor=west, text width=4.2cm, font=\small] at ([xshift=0.5cm]FIG.east)
      {Contact phase\\[2pt]{\scriptsize\color{black!60} $\delta < 0$ for $t < 0.3\,T$}};
    \cornerJump{ZOOM}
    \linkBox{contact}{s1_contact}{ZOOM}   % outside the scope: page units
  \end{tikzpicture}
\end{frame}
```

- Figure paths are relative to the deck folder (`<deck dir>/fig/...`); the standalone
  build runs there and the bundle uses `\subimport`, so the same path works in both.
- Use vector PDF figures; the web viewer keeps them sharp.
- To spotlight the region in steps, draw the red frame only `\only<2>{...}` and dim the
  rest of the picture as in pattern 1.

---

## 6. Matplotlib Figures That Match the Slides

Matplotlib defaults (sans-serif labels, thick ticks, colour cycle) clash with serif math
and Rule 4. Before plotting:

```python
import matplotlib as mpl
mpl.rcParams.update({
    "font.family": "serif", "mathtext.fontset": "cm",   # same look as the slide math
    "font.size": 11, "axes.linewidth": 0.6,
    "axes.prop_cycle": mpl.cycler(color=["black", "#7f7f7f", "#C81818"]),
    "savefig.bbox": "tight", "savefig.transparent": True,
})
fig, ax = plt.subplots(figsize=(3.4, 2.3))   # 3.4 in = 8.6 cm: shown at width=8.6cm, no rescaling
```

Size the figure in inches at the width it will be shown on the slide so font sizes on
the slide equal those in the script. Red is for the one curve the slide
is about.

---

## 7. Notation Hygiene

- **Scalars**: italic, never `\mathbf`. Bold headings around math are safe here:
  `\bfseries` does not embolden math in this theme.
- **Vectors and matrices**: `\mathbf{u}`, `\mathbf{n}`, `\mathbf{A}` (or the project's
  recorded convention, see charter Rule 5).
- **Acronyms in titles**: `\mbox{PDE-ODE}`, `\mbox{FEM-BEM}` to prevent line breaks.
- **Title placement**: on `[plain]` title frames, anchor the title block inside
  `tikzpicture[remember picture, overlay]` at `current page.north west` instead of using
  `\vspace` (Beamer centres plain frames vertically).

---

## 8. Compile Errors and What They Mean

`make` prints the first error with its `file:line`. Beamer often reports the line of
`\end{frame}`, not the faulty line; `make check` (lint) points at the real line for the
known traps.

| Message | Usual cause |
|---|---|
| `Missing \endcsname inserted` at `\end{frame}` | `\alt<>` / `\only<>` inside TikZ options (pattern 1) |
| `Package pgfkeys Error: I do not know the key` | typo in a TikZ option, or a library missing from the theme |
| `Undefined control sequence \linkBox` | wrapper not loading the theme: run `make sync` |
| `File 'fig/x.pdf' not found` | figure path not relative to the deck folder |
| `I can't find the format file` | broken pdflatex on PATH: run `make doctor` |
| Link lands on the wrong page in the viewer | `\linkBox` inside a scaled scope, or label on the wrong frame |
