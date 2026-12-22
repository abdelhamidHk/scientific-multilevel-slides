#!/usr/bin/env python3
"""Scaffold a complete, ready-to-compile multi-level scientific presentation repository.

Usage:
  python3 init_presentation.py --out <new_dir> [--config decks.json] [--logos dir] [--title T] [--author A]
  python3 init_presentation.py --out <existing_project> --upgrade   # refresh tooling, keep slides
"""
import argparse
import datetime
import json
import os
import shutil
import stat
import subprocess
import sys


DEFAULT_MANIFEST = {
    "title": "Coupled Multi-Scale Numerical Framework",
    "subtitle": "Implicit Formulation, Operator Coupling, and Discretization Analysis",
    "author": "Author Name",
    "date": "December 2026",
    "short_title": "Multi-Level Scientific Presentation",
    "download_filename": "scientific_presentations.html",
    "logos": {
        "left_banner": [],
        "left_title": [],
        "right": "",
    },
    "decks": [
        {
            "id": "overview",
            "level": 0,
            "dir": "00_overview",
            "file": "00_overview",
            "title": "Conference Overview",
            "subtitle": "Implicit Formulation, Operator Coupling, and Discretization Analysis",
            "title_tex": "Coupled Multi-Scale Numerical Framework",
        },
        {
            "id": "formulation",
            "level": 1,
            "dir": "01_formulation",
            "file": "01_formulation",
            "title": "Governing Formulation",
            "subtitle": "Conservation Laws and Interfacial Jump Conditions",
            "parent_deck": "overview",
            "parent_label": "s0_equations",
            "entry_label": "s1_formulation",
        },
        {
            "id": "coupling",
            "level": 1,
            "dir": "01_coupling",
            "file": "01_coupling",
            "title": "Coupled Solver Architecture",
            "subtitle": "Fixed-Point Iteration and Block Linear System",
            "parent_deck": "overview",
            "parent_label": "s0_coupling",
            "entry_label": "s1_coupling",
        },
        {
            "id": "derivation",
            "level": 2,
            "dir": "01_coupling/02_derivation",
            "file": "02_derivation",
            "title": "Linear Algebra & Preconditioning",
            "subtitle": "Block Schur Complement and Krylov Acceleration",
            "parent_deck": "coupling",
            "parent_label": "s1_coupling",
            "entry_label": "s2_derivation",
        },
    ],
}

STARTER_OVERVIEW_CONTENT = r"""% ============================================================================
% 00_overview/content.tex — Level 0 Starter (Single White Bar + 6 Rules)
% ============================================================================

% --- SLIDE 1 : TITLE ---
\begin{frame}[plain, label=s0_title]
  \mainTitleBody{%
    \begin{scope}[shift={($(current page.east)+(-4.20cm, -0.20cm)$)}, scale=0.84]
      \draw[black!18, line width=0.35pt] (0,-2.1) grid[step=0.6] (4.2,2.1);
      \foreach \y in {-1.2, 0.0, 1.2} {
        \draw[-{Stealth[length=4.5pt]}, black!72, line width=0.85pt] (-0.35, \y) -- (0.30, \y);
      }
      \node[font=\footnotesize, color=black!85] at (-0.12, 1.55) {$\mathbf{u}$};
      \node[font=\footnotesize, color=black!85] at (0.55, 1.82) {$\Omega_1$};
      \fill[black!7, draw=FocusRed, line width=1.4pt] (2.10, 0.0) circle (1.28cm);
      \node[font=\small, color=black!90] at (2.10, 0.0) {$\Omega_2$};
      \coordinate (P) at ({2.10 + 1.28*cos(40)}, {1.28*sin(40)});
      \draw[-{Stealth[length=4.5pt]}, FocusRed, line width=1.05pt]
        (P) -- ++({0.58*cos(40)}, {0.58*sin(40)})
        node[above right=-1pt, font=\scriptsize, color=FocusRed] {$\mathbf{n}$};
      \node[font=\footnotesize, color=FocusRed] at (3.55, -1.18) {$\Sigma$};
      \draw[FocusRed!75, line width=0.55pt] (3.32,-1.12) -- ({2.10 + 1.28*cos(-38)}, {1.28*sin(-38)});
    \end{scope}
  }
\end{frame}

% --- SLIDE 2 : GOVERNING EQUATIONS (2-step progressive spotlight + direct click) ---
\begin{frame}[label=s0_equations]{Governing Equations \& Jump Conditions}
  \only<1>{\def\opVol{1.0}\def\opSig{1.0}\def\colSig{black!30}\def\lwSig{0.6pt}}
  \only<2>{\def\opVol{0.22}\def\opSig{1.0}\def\colSig{FocusRed}\def\lwSig{1.25pt}}

  \begin{tikzpicture}[remember picture, overlay]
    \begin{scope}[shift={($(current page.west)+(0.55cm, -0.25cm)$)}]
      \begin{scope}[opacity=\opVol]
        \node[
          anchor=north west, draw=black!28, line width=0.6pt, fill=white,
          inner xsep=8pt, inner ysep=9pt, text width=9.40cm, align=left
        ] (EQ1) at (0.0, 2.55) {%
          \normalsize
          \begin{minipage}{7.85cm}
            $\partial_t(\rho \phi) + \nabla\!\cdot\!\big(\rho\mathbf{u}\phi + \mathbf{j}\big) = \dot{\omega}$
          \end{minipage}\hfill
          {\scriptsize\color{black!75} in $\Omega_1$}
        };
        \node[
          draw=black!28, line width=0.6pt, fill=white,
          inner xsep=8pt, inner ysep=9pt, text width=9.40cm, align=left,
          below=0.30cm of EQ1.south west, anchor=north west
        ] (EQ2) {%
          \normalsize
          \begin{minipage}{7.85cm}
            $\partial_t(\varepsilon\rho \phi_2) + \nabla\!\cdot\!\big(\rho\mathbf{u}\phi_2 + \mathbf{j}_2\big) = \dot{\omega}_2$
          \end{minipage}\hfill
          {\scriptsize\color{black!75} in $\Omega_2$}
        };
      \end{scope}

      \begin{scope}[opacity=\opSig]
        \node[
          draw=\colSig, line width=\lwSig, fill=white,
          inner xsep=8pt, inner ysep=9pt, text width=9.40cm, align=left,
          below=0.30cm of EQ2.south west, anchor=north west
        ] (EQS) {%
          \normalsize
          \begin{minipage}{7.85cm}
            $\phi|_\Sigma = \phi_2|_\Sigma = \phi_\Sigma,\qquad (\mathbf{F}_1 - \mathbf{F}_2)\!\cdot\!\mathbf{n} = \dot{\omega}_\Sigma$
          \end{minipage}\hfill
          {\scriptsize\color{FocusRed} on $\Sigma$}
        };
      \end{scope}
    \end{scope}

    % Right schematic: interface pillbox
    \begin{scope}[shift={($(current page.west)+(10.75cm, -1.85cm)$)}]
      \fill[black!8] (0.0, 1.15) rectangle (2.30, 3.35);
      \fill[white]   (2.30, 1.15) rectangle (4.60, 3.35);
      \draw[black!22, line width=0.45pt] (0.0, 1.15) rectangle (4.60, 3.35);
      \draw[FocusRed, line width=1.7pt] (2.30, 1.15) -- (2.30, 3.35);
      \draw[black!85, dashed, line width=0.9pt] (1.84, 1.48) rectangle (2.76, 2.82);
      \draw[-{Stealth[length=4.5pt]}, FocusRed, line width=1.05pt]
        (2.30, 3.06) -- (3.02, 3.06) node[right=1pt, font=\scriptsize, color=FocusRed] {$\mathbf{n}$};
      \draw[-{Stealth[length=5pt]}, black!88, line width=1.15pt]
        (0.34, 2.18) -- (1.76, 2.18) node[midway, above=2pt, font=\scriptsize, color=black!90] {$\mathbf{F}_2\!\cdot\!\mathbf{n}$};
      \draw[-{Stealth[length=5pt]}, black!88, line width=1.15pt]
        (2.84, 2.18) -- (4.26, 2.18) node[midway, above=2pt, font=\scriptsize, color=black!90] {$\mathbf{F}_1\!\cdot\!\mathbf{n}$};
      \fill[FocusRed] (2.30, 2.18) circle (2.3pt);
      \node[font=\scriptsize, color=FocusRed, fill=white, fill opacity=0.92, text opacity=1, inner sep=1pt] at (2.30, 1.31) {$\dot{\omega}_\Sigma$};
      \node[font=\scriptsize, color=black!85, anchor=north west] at (0.08, 3.30) {$\Omega_2$};
      \node[font=\scriptsize, color=black!85, anchor=north east] at (4.52, 3.30) {$\Omega_1$};
      \node[font=\scriptsize, color=FocusRed, anchor=south] at (2.30, 3.35) {$\Sigma$};
    \end{scope}

    % Direct click-on-problem hotspot (zero buttons!)
    \cornerJump{EQS}
    \linkBox{formulation}{s1_formulation}{EQS}
  \end{tikzpicture}
  \slideCite{1: Reference Author et al., Journal (Year)}
\end{frame}

% --- SLIDE 3 : TWO-SOLVER COUPLING ARCHITECTURE (Rule 3 & 4) ---
\begin{frame}[label=s0_coupling]{Coupled Solver Architecture}
  \begin{tikzpicture}[remember picture, overlay]
    \begin{scope}[shift={($(current page.west)+(0.55cm, -0.30cm)$)}]
      \node[
        anchor=north west, draw=Steel, line width=0.9pt, fill=white,
        inner xsep=7pt, inner ysep=5pt, text width=6.05cm, align=left
      ] (EQA) at (0.0, 3.45) {%
        {\scriptsize\bfseries\color{Steel} Sub-Problem A (Scalar Transport)}\\[4pt]
        {\scriptsize $\partial_t(\rho\phi) + \nabla\!\cdot\!(\rho\mathbf{u}\phi + \mathbf{j}) = \dot{\omega}$}
      };
      \node[
        anchor=north west, draw=Ochre, line width=0.9pt, fill=white,
        inner xsep=7pt, inner ysep=5pt, text width=6.05cm, align=left
      ] (EQB) at (0.0, 1.65) {%
        {\scriptsize\bfseries\color{Ochre} Sub-Problem B (Field / Flow)}\\[4pt]
        {\scriptsize $\mathbf{A}\mathbf{u} + \mathbf{B}^T p = \mathbf{f},\qquad \mathbf{B}\mathbf{u} + \mathbf{D}p = \mathbf{s}$}
      };
    \end{scope}

    \begin{scope}[shift={($(current page.west)+(8.25cm, -0.30cm)$)}]
      \node[font=\footnotesize, text=black!90] (ST0) at (2.85, 3.35)
        {$\big(\,\phi^n,\; p^n,\; \mathbf{u}^{(m-1)}\,\big)$};
      \node[
        draw=Steel, line width=1.0pt, fill=white, rounded corners=5pt,
        text width=5.25cm, inner xsep=8pt, inner ysep=7pt, align=center
      ] (SOLA) at (2.85, 1.95) {%
        {\footnotesize\bfseries\color{Steel} 1. Implicit Scalar Solver}\\[4pt]
        {\scriptsize Nonlinear Newton--Krylov step}
      };
      \node[font=\footnotesize, text=black!90] (ST1) at (2.85, 0.55)
        {$\big(\,{\color{FocusRed}\phi^{(m)}},\; p^n,\; \mathbf{u}^{(m-1)}\,\big)$};
      \node[
        draw=Ochre, line width=1.0pt, fill=white, rounded corners=5pt,
        text width=5.25cm, inner xsep=8pt, inner ysep=6pt, align=center
      ] (SOLB) at (2.85, -1.15) {%
        {\footnotesize\bfseries\color{Ochre} 2. Coupled Block Solver}\\[4pt]
        $\displaystyle
          \begin{pmatrix} \mathbf{A} & \mathbf{B}^T \\ \mathbf{B} & \mathbf{D} \end{pmatrix}
          \begin{pmatrix} \mathbf{u}^{(m)} \\ p^{(m)} \end{pmatrix}
          = \begin{pmatrix} \mathbf{f} \\ \mathbf{s} \end{pmatrix}
        $
      };
      \node[font=\footnotesize, text=black!90] (ST2) at (2.85, -2.72)
        {$\big(\,\phi^{(m)},\; {\color{FocusRed}p^{(m)},\; \mathbf{u}^{(m)}}\,\big)$};

      \draw[-{Stealth[length=5pt]}, black!80, line width=0.9pt] (ST0.south) -- (SOLA.north);
      \draw[-{Stealth[length=5pt]}, black!80, line width=0.9pt] (SOLA.south) -- (ST1.north);
      \draw[-{Stealth[length=5pt]}, black!80, line width=0.9pt] (ST1.south) -- (SOLB.north);
      \draw[-{Stealth[length=5pt]}, black!80, line width=0.9pt] (SOLB.south) -- (ST2.north);
      \draw[-{Stealth[length=5.5pt]}, FocusRed, line width=1.15pt]
        (ST2.east) -- (6.45, -2.72) -- (6.45, 3.35) -- (ST0.east);
      \node[rotate=-90, font=\scriptsize, color=FocusRed, fill=white, inner sep=2pt]
        at (6.45, 0.30) {{\bfseries Fixed-point loop} ($m = 1, 2$)};
    \end{scope}

    \draw[-{Stealth[length=5.5pt]}, Steel, line width=1.05pt] (EQA.east) to[out=-8, in=180] (SOLA.west);
    \draw[-{Stealth[length=5.5pt]}, Ochre, line width=1.05pt] (EQB.east) to[out=-25, in=175] (SOLB.west);

    % Direct click hotspots
    \cornerJump{SOLA}
    \linkBox{formulation}{s1_formulation}{SOLA}
    \cornerJump{SOLB}
    \linkBox{coupling}{s1_coupling}{SOLB}
  \end{tikzpicture}
\end{frame}
"""

STARTER_COUPLING_CONTENT = r"""% ============================================================================
% 01_coupling/content.tex — Level 1 Companion Deck (links deeper to Level 2)
% Step layout: figure on the left, three short steps on the right, one lit at a time.
% ============================================================================
\begin{frame}[label=s1_coupling]{Coupled Block Formulation}
                                  {\returnLink{overview}{s0_coupling}}
  \spotlights{A,B,C}
  \begin{tikzpicture}[remember picture, overlay]
    % Figure: block structure of the matrix
    \begin{scope}[shift={($(current page.west)+(0.60cm, -2.60cm)$)}]
      \begin{scope}[opacity=\stepOp{A}]
        \fill[black!10] (0,1.30) rectangle (3.90,5.20);
        \draw[black!70, line width=1.0pt] (0.12,5.08) -- (3.78,1.42);
        \node[font=\normalsize, fill=black!10, inner sep=2pt] at (1.95,3.25) {$\mathbf{A}$};
        \node[font=\normalsize] at (4.55,3.25) {$\mathbf{B}^T$};
        \node[font=\normalsize] at (1.95,0.65) {$\mathbf{B}$};
      \end{scope}
      \node[font=\normalsize, color=FocusRed, opacity=\stepOp{B}] at (4.55,0.65) {$\mathbf{D}$};
      \draw[black!85, line width=0.9pt] (0,0) rectangle (5.20,5.20);
      \draw[black!60, line width=0.6pt] (3.90,0) -- (3.90,5.20) (0,1.30) -- (5.20,1.30);
    \end{scope}
    % Steps
    \begin{scope}[shift={($(current page.west)+(7.60cm, 0.00cm)$)}]
      \stepText{A}{(0,3.10)}{7.4cm}{1. Two unknowns, one linear system}{%
        $\displaystyle
          \begin{pmatrix} \mathbf{A} & \mathbf{B}^T \\ \mathbf{B} & \mathbf{D} \end{pmatrix}
          \begin{pmatrix} \mathbf{u} \\ \mathbf{p} \end{pmatrix}
          = \begin{pmatrix} \mathbf{f} \\ \mathbf{s} \end{pmatrix}$}
      \stepText{B}{(0,0.90)}{7.4cm}{2. Eliminate $\mathbf{u}$: Schur complement}{}
      \stepBox{B}{SCH}{(0,0.35)}{$\displaystyle \mathbf{S} = \mathbf{D} - \mathbf{B}\,\mathbf{A}^{-1}\mathbf{B}^T$}
      \stepText{C}{(0,-1.20)}{7.4cm}{3. Precondition, then iterate}{%
        {\small approximate $\mathbf{A}^{-1}$ and $\mathbf{S}^{-1}$ inside a Krylov solver}}
    \end{scope}

    % Direct click into the Level 2 derivation (outside the scopes: page units)
    \begin{scope}[opacity=\stepOp{B}]\cornerJump{SCH}\end{scope}
    \linkBox{derivation}{s2_derivation}{SCH}
  \end{tikzpicture}
  \slideCite{1: Reference Author et al., Journal (Year)}
\end{frame}
"""


SCRIPTS = ("sync_decks.py", "compile.py", "doctor.py", "check_links.py", "lint_deck.py",
           "render_png.py", "fill_width.py", "build_web.py", "update_gh_pages.sh")

AGENTS_MD = """# {title} — multi-level Beamer presentation

Built with the `scientific-multilevel-slides` skill. Load that skill before editing slides.

## Start of every session
1. Read `tracking/00_RESUME.md`, then `tracking/04_storyboard.md`, `tracking/02_progress.md`
   and `tracking/03_decisions.md`. `CHARTER.md` holds the visual rules.
2. Never re-introduce a pattern listed under "Rejected" in `tracking/03_decisions.md`.
3. A fact on a slide comes from its source (paper, code, data), read again before writing it. When the
   method changes, look for the old version in every deck (`grep -rn --include=content.tex`), not only on one slide.

## Layout
- `decks.json` is the only place decks are declared; after editing it run `make sync`.
- Slides live in `<deck dir>/content.tex`. Every other `.tex` (wrappers, `main.tex`) is generated.

## Commands
- `make doctor` (first time, or when pdflatex fails), `make all`, `make check`,
  `make png DECK=<id>` then open `png/<id>/_sheet.png` before showing slides to the user.
- `make margins` (free margins of every slide), `make fill SLIDE=<label>` (the slide fills its width).

## Done means
`make check` passes, the edited slides were looked at as PNG, `tracking/02_progress.md` updated.
"""


def copy_tooling(skill_root, out):
    """Theme, scripts, Makefile and charter: owned by the skill, refreshed by --upgrade."""
    os.makedirs(os.path.join(out, "common"), exist_ok=True)
    shutil.copy2(os.path.join(skill_root, "resources", "style_scientific.sty"),
                 os.path.join(out, "common", "style_scientific.sty"))
    shutil.copy2(os.path.join(skill_root, "resources", "Makefile"), os.path.join(out, "Makefile"))
    shutil.copy2(os.path.join(skill_root, "references", "charter_rules.md"), os.path.join(out, "CHARTER.md"))
    scripts_dst = os.path.join(out, "scripts")
    os.makedirs(scripts_dst, exist_ok=True)
    for sc in SCRIPTS:
        dst = os.path.join(scripts_dst, sc)
        shutil.copy2(os.path.join(skill_root, "scripts", sc), dst)
        st = os.stat(dst)
        os.chmod(dst, st.st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    shutil.copytree(os.path.join(skill_root, "resources", "viewer"), os.path.join(scripts_dst, "viewer"), dirs_exist_ok=True)
    gi = os.path.join(out, ".gitignore")
    wanted = ["__pycache__/", "build/", "pdf/", "web/", "png/", ".toolchain.mk", "*.aux", "*.log", "*.nav", "*.out", "*.snm", "*.toc"]
    have = open(gi).read().split() if os.path.exists(gi) else []
    with open(gi, "a", encoding="utf-8") as f:
        for w in wanted:
            if w not in have:
                f.write(w + "\n")


def write_if_absent(path, text):
    if os.path.exists(path):
        return False
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return True


def main():
    parser = argparse.ArgumentParser(description="Scaffold a multi-level scientific Beamer presentation.")
    parser.add_argument("--out", required=True, help="Target directory (must be empty or absent, unless --upgrade).")
    parser.add_argument("--config", help="Path to a decks.json manifest to start from.")
    parser.add_argument("--logos", help="Directory of logo PNGs to copy into <out>/common/logos/.")
    parser.add_argument("--title", help="Talk title (overrides the manifest).")
    parser.add_argument("--subtitle", help="Talk subtitle (overrides the manifest).")
    parser.add_argument("--author", help="Author line (overrides the manifest).")
    parser.add_argument("--date", help="Date line (default: current month and year).")
    parser.add_argument("--upgrade", action="store_true",
                        help="Existing project: refresh theme, scripts, Makefile, CHARTER.md, then sync. "
                             "Never touches decks.json, content.tex or tracking/.")
    args = parser.parse_args()

    skill_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    out = os.path.abspath(args.out)

    if args.upgrade:
        if not os.path.isfile(os.path.join(out, "decks.json")):
            sys.exit(f"[FAIL] {out} has no decks.json: nothing to upgrade.")
        copy_tooling(skill_root, out)
        write_if_absent(os.path.join(out, "AGENTS.md"), AGENTS_MD.format(title=json.load(open(os.path.join(out, "decks.json")))["title"]))
        write_if_absent(os.path.join(out, "CLAUDE.md"), "@AGENTS.md\n")
        subprocess.run([sys.executable, os.path.join(out, "scripts", "sync_decks.py"), out], check=True)
        print(f"[DONE] Upgraded tooling in {out} (slides, decks.json and tracking/ untouched).")
        return

    if os.path.isdir(out) and os.listdir(out):
        sys.exit(f"[FAIL] {out} is not empty. Scaffold into a new directory, or use --upgrade on an existing project.")
    os.makedirs(out, exist_ok=True)

    if args.config:
        with open(args.config, "r", encoding="utf-8") as f:
            manifest = json.load(f)
    else:
        manifest = json.loads(json.dumps(DEFAULT_MANIFEST))
    manifest["date"] = (args.date or (manifest.get("date") if args.config else None)
                        or datetime.date.today().strftime("%B %Y"))
    for key in ("title", "subtitle", "author"):
        if getattr(args, key):
            manifest[key] = getattr(args, key)
            if key in ("title", "subtitle"):
                manifest["decks"][0].pop(key + "_tex", None)

    if args.logos and os.path.isdir(args.logos):
        dst_logos = os.path.join(out, "common", "logos")
        os.makedirs(dst_logos, exist_ok=True)
        copied = []
        for fn in sorted(os.listdir(args.logos)):
            if fn.lower().endswith((".png", ".jpg", ".jpeg", ".pdf")):
                shutil.copy2(os.path.join(args.logos, fn), os.path.join(dst_logos, fn))
                copied.append(f"common/logos/{fn}")
        if copied and not any(manifest.get("logos", {}).values()):
            manifest["logos"] = {"left_banner": copied[:-1] or copied, "left_title": copied[:-1] or copied,
                                 "right": copied[-1] if len(copied) > 1 else ""}
            print(f"       logos: {', '.join(copied)} (last one on the right; adjust in decks.json)")

    with open(os.path.join(out, "decks.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
        f.write("\n")

    copy_tooling(skill_root, out)
    write_if_absent(os.path.join(out, "AGENTS.md"), AGENTS_MD.format(title=manifest.get("title", "Presentation")))
    write_if_absent(os.path.join(out, "CLAUDE.md"), "@AGENTS.md\n")

    # Rich starter slides only with the built-in demo manifest
    if not args.config:
        os.makedirs(os.path.join(out, "00_overview"), exist_ok=True)
        write_if_absent(os.path.join(out, "00_overview", "content.tex"), STARTER_OVERVIEW_CONTENT)
        os.makedirs(os.path.join(out, "01_coupling"), exist_ok=True)
        write_if_absent(os.path.join(out, "01_coupling", "content.tex"), STARTER_COUPLING_CONTENT)

    write_tracking_sheets(out, manifest)

    subprocess.run([sys.executable, os.path.join(out, "scripts", "sync_decks.py"), out], check=True)
    print(f"[DONE] Scaffolded multi-level presentation in {out}")
    print("       Next: cd into it, then `make doctor && make all`")


def write_tracking_sheets(out_dir, manifest):
    """Create persistent session-handoff, scoping, progress, and decision sheets."""
    tracking_dir = os.path.join(out_dir, "tracking")
    os.makedirs(tracking_dir, exist_ok=True)

    title = manifest.get("title", "Scientific Presentation")
    subtitle = manifest.get("subtitle", "")
    author = manifest.get("author", "Author Name")
    decks = manifest.get("decks", [])

    # 00_RESUME.md
    resume_md = f"""# Session Resume Guide (Safe `/clear` Handoff)

> Claude Code and Antigravity load `CLAUDE.md` / `AGENTS.md` automatically, and both point here.
> Other agents: *"Read all files in `tracking/` and `CHARTER.md` before making any edits, then let us continue slide by slide."*

---

## Project Overview

| Field | Value |
|---|---|
| **Title** | {title} |
| **Subtitle** | {subtitle} |
| **Author** | {author} |
| **Decks** | {len(decks)} modular decks configured in `decks.json` |
| **Design Charter** | Single White Bar layout + 6 fixed rules (`CHARTER.md`) |

---

## Build, Verification & Publishing Commands

```bash
make doctor       # Pick a working pdflatex, check mutool / poppler
make sync         # After editing decks.json: registry, decks.mk, wrappers, main.tex
make all          # Standalone PDFs + bundle main.pdf + make check + web/
make check        # Links + deck tree (reachable, returning) + charter lint
make png DECK=id  # png/<id>/p-NN.png + png/<id>/_sheet.png for visual review
make margins      # Free margins of every slide, in cm
make fill SLIDE=l # Enlarge the two columns of a slide until it fills its width
make pages        # make all + update local orphan gh-pages branch
git push origin main gh-pages   # Publish sources + 1-link GitHub Pages viewer
```

## Mandatory Resume Protocol
1. Read `tracking/04_storyboard.md`, `tracking/01_scoping.md` and `tracking/03_decisions.md` before editing any slide (never re-introduce rejected layout choices).
2. Iterate **slide by slide**: edit, `make check`, `make png DECK=<id>`, look at the sheet, then show the user.
3. After each completed batch of slides, update `tracking/02_progress.md` and `tracking/03_decisions.md` before committing.
"""

    # 01_scoping.md
    deck_rows = []
    for d in decks:
        lvl = d.get("level", 0)
        parent = d.get("parent_deck", "—")
        entry = d.get("entry_label", "s0_title" if lvl == 0 else "—")
        deck_rows.append(
            f"| `{d['id']}` | {lvl} | `{d['dir']}/` | {d.get('title', d['id'])} | `{parent}` | `{entry}` |"
        )
    deck_table = "\n".join(deck_rows)

    scoping_md = f"""# Scoping Sheet — Charter, Notation & Deck Map

## 1. Visual Standard
The rules live in `CHARTER.md` (single source; `make check` enforces the checkable ones).
Project-specific departures from the charter, if any, are recorded in `tracking/03_decisions.md`.

| Item | Value for this talk |
|---|---|
| Audience | *(e.g. conference session, thesis jury, group meeting)* |
| Talk length | *(minutes → about one level-0 slide per minute)* |
| Language | English |
| Vector convention | upright bold `\\mathbf{{u}}` (house style; ISO 80000-2 would be bold italic) |

---

## 2. Unified Notation Registry

*Fill and lock every physical symbol used across all levels so notation never drifts between decks.*

| Quantity | Symbol (LaTeX) | Type | Notes |
|---|---|---|---|
| Density | `$\\rho$` | Scalar (italic) | Fluid / phase density |
| Velocity field | `$\\mathbf{{u}}$` | Vector (upright bold) | Never italic |
| Pressure | `$p$` | Scalar (italic) | — |
| Transported scalar | `$\\phi$` | Scalar (italic) | Generic conserved quantity |
| Diffusive flux | `$\\mathbf{{j}}$` | Vector (upright bold) | — |
| Unit outward normal | `$\\mathbf{{n}}$` | Vector (upright bold) | Oriented from $\\Omega_2$ to $\\Omega_1$ |
| Interface | `$\\Sigma$` | Domain / set (upright) | Separating $\\Omega_1$ and $\\Omega_2$ |

---

## 3. Multi-Level Deck Hierarchy (`decks.json`)

| Deck ID | Level | Directory | Title | Parent Deck | Entry Label |
|---|---|---|---|---|---|
{deck_table}
"""

    # 02_progress.md
    prog_rows = []
    for d in decks:
        lvl = d.get("level", 0)
        status = "Starter ready — ready for slide-by-slide authoring" if lvl == 0 else "Scaffolded — pending content"
        prog_rows.append(
            f"| `{d['dir']}` | {lvl} | Pending | Pending | {status} |"
        )
    prog_table = "\n".join(prog_rows)

    progress_md = f"""# Progress Tracker — Deck & Slide Status

## Global Deck Status

| Deck | Level | Charter | Verified (`make all` + PNG) | Status & Next Action |
|---|---|---|---|---|
{prog_table}

---

## Slide-by-Slide Log (Level 0)

| Slide | Label | Overlays | Clickable Hotspots (`\\linkBox`) | Status |
|---|---|---|---|---|
| 1 | `s0_title` | 1 | — | Starter generated |
| 2 | `s0_equations` | 2 | `EQS` $\\to$ `formulation` | Starter generated |
| 3 | `s0_coupling` | 1 | `SOLA` $\\to$ `formulation`, `SOLB` $\\to$ `coupling` | Starter generated |

---

## Immediate Next Steps
- [ ] Populate the notation table in `tracking/01_scoping.md`.
- [ ] Customize `decks.json` metadata, logos, and deck hierarchy (`make sync`).
- [ ] Author and visually verify Level 0 slides one by one (`make all`).
- [ ] Author companion Level 1 and Level 2 decks and record milestones below.
"""

    # 03_decisions.md
    decisions_md = """# Decision Log & Technical Guardrails

*Record every settled design, notation, or methodological choice here so future sessions never revert it.*

---

## 1. Settled Decisions

| Date | Decision | Rationale |
|---|---|---|
| Initial | Locked Single White Bar layout + 6 scientific design rules | Clean conference aesthetic, maximal whitespace, visual consistency across all levels |
| Initial | Direct click-on-problem drill-down (`\\linkBox` + `1.5 mm` `↗` chevron + `↩` return) | Removes slide UI clutter while keeping instant multi-level navigation in PDF and browser |
| Initial | Standalone per-deck PDFs + `web/index.html` + single-file `web/presentations.html` | Fast compilation, 100% link verification via `mutool`, 1-link GitHub Pages & offline sharing |

---

## 2. Rejected Patterns (Do Not Re-Introduce)
- Printing `Level 0` / `Level 1` badges or text navigation buttons on slides.
- Grey prose bullet boxes or `\\card` paragraphs exceeding 30–40 words per slide.
- Source-code variable names, internal solver flags, or informal phrasing on slides.
- Bold scalar symbols or italicized vector symbols (breaks the notation convention).

---

## 3. Verified LaTeX / TikZ Guardrails
- Never embed `\\alt<...>` inside TikZ key options (`opacity=`, `draw=`, `line width=`); define plain macros (`\\only<k>{\\def\\opA{...}}`) at the top of the frame.
- Place `anchor=north west` **after** `below=... of NODE.south west` when chaining nodes vertically.
- Place `\\linkBox{deck}{label}{node}` **outside** scaled TikZ scopes (`scale=` or `zoom=`) so PDF link rectangles match exact page coordinates.
- Wrap multi-line TikZ title nodes in `\\raggedright` to prevent `Underfull \\hbox` warnings.
"""

    story_rows = []
    for d in decks[1:]:
        story_rows.append(
            f"| `{d.get('parent_deck', '?')}#{d.get('parent_label', '?')}` | *(the question this answers)* | `{d['id']}` (level {d.get('level', 1)}) | *(one sentence)* |"
        )
    storyboard_md = f"""# Storyboard — what each slide says, and what each click answers

Fill this BEFORE writing TikZ. Method: `references/storyboard_method.md` of the skill.

## Level 0 — the talk ({title})

One line per logical slide (overlays of the same frame share one line).

| # | Label | Message (one sentence the audience must keep) | Anchor (equation / figure kept fixed) | Overlay steps | Hotspots → deck |
|---|---|---|---|---|---|
| 1 | `s0_title` | *(the claim of the talk)* | title schematic | 1 | — |

## Drill-downs — anticipated questions

Each companion deck exists because someone in the room may ask one precise question.

| Clicked on | Question it answers | Deck | Answer in one sentence |
|---|---|---|---|
{chr(10).join(story_rows)}

## Cut list
Material that is true but answers no question above: leave it out, or park it here.
"""

    files = {
        "00_RESUME.md": resume_md,
        "01_scoping.md": scoping_md,
        "02_progress.md": progress_md,
        "03_decisions.md": decisions_md,
        "04_storyboard.md": storyboard_md,
    }
    for fname, content in files.items():
        path = os.path.join(tracking_dir, fname)
        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)


if __name__ == "__main__":
    main()
