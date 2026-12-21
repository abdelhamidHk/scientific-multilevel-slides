# Beamer & TikZ Patterns Cookbook

Battle-tested patterns implementing Format B + the 6 rules with zero layout
shift, exact PDF `/GoToR` hotspots, and clean SVG export.

---

## 1. Progressive Spotlight Without Layout Shift

**Never** put `\alt<2>{...}{...}` directly inside TikZ key values (`opacity=`,
`draw=`, `line width=`), because PGF cannot expand `\alt`. Instead, define plain
TeX macros per overlay at the top of the frame:

```latex
\begin{frame}[label=s0_equations]{Governing Equations \& Jump Conditions}
  \only<1>{\def\opVol{1.0}\def\opFocus{1.0}\def\colFocus{black!30}\def\lwFocus{0.6pt}}
  \only<2>{\def\opVol{0.20}\def\opFocus{1.0}\def\colFocus{FocusRed}\def\lwFocus{1.25pt}}

  \begin{tikzpicture}[remember picture, overlay]
    \begin{scope}[shift={($(current page.west)+(0.55cm, -0.25cm)$)}]
      \begin{scope}[opacity=\opVol]
        \node[anchor=north west, draw=black!28, line width=0.6pt, fill=white,
              inner xsep=7pt, inner ysep=4.5pt, text width=9.4cm, align=left] (EQ1) at (0, 3.60) {%
          \small $\partial_t \phi + \nabla\!\cdot\!(\mathbf{u}\phi) = \nabla\!\cdot\!(D\nabla\phi)$
        };
      \end{scope}

      \begin{scope}[opacity=\opFocus]
        \node[draw=\colFocus, line width=\lwFocus, fill=white,
              inner xsep=7pt, inner ysep=5pt, text width=9.4cm, align=left,
              below=0.18cm of EQ1.south west, anchor=north west] (EQ2) {%
          \small $(\mathbf{F}^+ - \mathbf{F}^-)\!\cdot\!\mathbf{n} = \dot{\omega}_\Sigma$
        };
      \end{scope}
    \end{scope}

    % Direct click hotspot (always placed OUTSIDE shifted/scaled scopes!)
    \cornerJump{EQ2}
    \linkBox{equations}{s1_jump}{EQ2}
  \end{tikzpicture}
  \slideCite{1: Author et al., Journal (Year)}
\end{frame}
```

**Important TikZ `positioning` rule**: always put `anchor=north west` **after**
`below=0.18cm of EQ1.south west` — otherwise `below=...` resets the anchor to
`north` and shifts the box left.

---

## 2. Direct Click-on-Problem Hotspots (`\linkBox` + `\cornerJump`)

`\linkBox{deckId}{labelId}{nodeName}` measures the exact bounding rectangle of
any TikZ node (or `\node[fit={(A) (B)}, inner sep=0pt] (GROUP) {};`) and emits
an invisible PDF `/GoToR` link annotation covering the **entire block**.

- Always invoke `\linkBox` **outside** any `scale=...` scope (right before `\end{tikzpicture}`) so `\x2-\x1` and `\y2-\y1` are exact 1:1 page dimensions.
- Wrap overlay-specific hotspots inside `\only<k>{...}` so dimmed background boxes are not accidentally clickable.
- `\cornerJump{nodeName}` places a `1.5 mm` neutral gray `↗` chevron in the top-right corner. For borderless blocks, place `\;\,\jumpGlyph` inline right after the block heading.

---

## 3. Companion Deck Return Icon (`\returnLink`)

On every Level 1 / Level 2 content frame, pass `\returnLink{parentDeck}{parentLabel}`
as the Beamer **framesubtitle** (second brace group of `\begin{frame}`):

```latex
\begin{frame}[label=s1_method]{Discrete Formulation}
                              {\returnLink{overview}{s0_method}}
  ...
\end{frame}
```

`style_scientific.sty` automatically places a discreet clickable `↩` icon beside
the bottom-right slide number — zero text clutter, native PDF `GoToR` + browser
support. On main Level 0 frames, omit the second brace group so only the bold
slide number appears.

---

## 4. Visual Two-Solver Coupling Architecture (Rule 3 & 4)

The **sole exception** where Blue (`Steel`) + Orange (`Ochre`) are used alongside
black/gray and Focus Red:

- Top-left: two white-filled framed sub-problem boxes (`draw=Steel` and `draw=Ochre`).
- Curved arrows (`to[out=-8, in=180]`) connecting each equation box to its rounded solver block on the right.
- Right vertical state flow: `(u^n, p^n, \phi^n)` $\to$ Solver 1 $\to$ intermediate state with **only updated variables in `FocusRed`** $\to$ Solver 2 $\to$ final state with **newly updated variables in `FocusRed`** $\to$ red outer feedback loop for predictor–corrector / fixed-point iterations.
- Bottom-left: Step 1 shows block matrix structure (`4×4` or `2×2` schematic); Step 2 dims the architecture (`opacity=0.26`), keeps the intermediate state illuminated (`opacity=1.0`), and displays a red spotlight box pointing straight to it.

---

## 5. ISO 80000-2 Math Hygiene Quick Check

- **Scalars in headings**: write `{\bfseries Energy balance} ($T_1, T_2$)` — NEVER `\textbf{Energy balance ($T_1, T_2$)}`.
- **Scalars in TikZ nodes**: use `font=\small` or `font=\scriptsize` — NEVER `font=\small\bfseries` on `$V_1$`, `$A_f$`, `$d_1$`.
- **Vectors**: always `\mathbf{u}`, `\mathbf{n}`, `\mathbf{x}`, `\mathbf{d}`, `\mathbf{F}`, `\mathbf{j}`, `\mathbf{U}`.
- **Acronyms in titles**: wrap hyphenated acronyms (`\mbox{PDE-ODE}`, `\mbox{FEM-BEM}`) to prevent awkward line breaks.
- **Title vertical positioning**: on `[plain]` title frames, place the title block inside `tikzpicture[remember picture, overlay]` anchored at `current page.north west` instead of relying on `\vspace` (Beamer centers plain frames vertically).
