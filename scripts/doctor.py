#!/usr/bin/env python3
"""Check the toolchain and pick a pdflatex that can really compile this theme.

Several pdflatex binaries often coexist (conda, TeX Live, MacTeX) and the first one
on PATH can be broken. Each candidate compiles a minimal beamer file loading every
package the theme needs; the first that succeeds is written to .toolchain.mk.

Usage: python3 scripts/doctor.py [--write .toolchain.mk]
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

PROBE = r"""\documentclass[aspectratio=169,10pt]{beamer}
\usepackage[utf8]{inputenc}\usepackage[T1]{fontenc}\usepackage{lmodern}\usepackage{microtype}
\usepackage{appendixnumberbeamer}\usepackage{booktabs}\usepackage{import}\usepackage{tikz}
\usetikzlibrary{arrows.meta,positioning,calc,shapes.geometric,patterns,backgrounds,fit}
\begin{document}\begin{frame}{T}$\mathbf{u}$\end{frame}\end{document}
"""


def candidates():
    seen, out = set(), []
    paths = os.environ.get("PATH", "").split(os.pathsep)
    extra = ["/usr/bin", "/usr/local/bin", "/Library/TeX/texbin", "/usr/local/texlive/2025/bin/x86_64-linux",
             "/usr/local/texlive/2024/bin/x86_64-linux", "/usr/local/texlive/2023/bin/x86_64-linux"]
    env_choice = os.environ.get("PDFLATEX")
    if env_choice and env_choice != "pdflatex":
        p = shutil.which(env_choice) or env_choice
        seen.add(os.path.realpath(p))
        out.append(p)
    for d in paths + extra:
        p = os.path.join(d, "pdflatex")
        if os.path.isfile(p) and os.access(p, os.X_OK):
            real = os.path.realpath(p)
            if real not in seen:
                seen.add(real)
                out.append(p)
    return out


def probe(pdflatex):
    with tempfile.TemporaryDirectory() as tmp:
        with open(os.path.join(tmp, "probe.tex"), "w") as f:
            f.write(PROBE)
        try:
            res = subprocess.run([pdflatex, "-interaction=nonstopmode", "-halt-on-error", "probe.tex"],
                                 cwd=tmp, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 text=True, errors="replace", timeout=120)
        except (OSError, subprocess.TimeoutExpired) as e:
            return False, str(e)
        if res.returncode == 0 and os.path.exists(os.path.join(tmp, "probe.pdf")):
            return True, ""
        missing = re.findall(r"File `([^']+)' not found", res.stdout)
        if missing:
            return False, "missing " + ", ".join(sorted(set(missing)))
        bang = [l for l in res.stdout.splitlines() if l.startswith("!") or "can't find" in l]
        return False, (bang or res.stdout.strip().splitlines() or ["unknown error"])[0][:160]


def main():
    write = None
    if len(sys.argv) == 3 and sys.argv[1] == "--write":
        write = sys.argv[2]

    ok = True
    print(f"python   {sys.version.split()[0]}" + ("" if sys.version_info >= (3, 8) else "  (need >= 3.8)"))
    chosen = None
    for c in candidates():
        good, why = probe(c)
        print(f"pdflatex {c}: {'OK' if good else 'FAIL - ' + why}")
        if good and chosen is None:
            chosen = c
    if chosen is None:
        ok = False
        print("  -> no working pdflatex. Install TeX Live (texlive-latex-extra, texlive-pictures, "
              "texlive-fonts-recommended) or MacTeX, or set PDFLATEX=/path/to/pdflatex.")

    for tool, pkg, needed in (("mutool", "mupdf-tools", True), ("pdftocairo", "poppler-utils", True),
                              ("pdftoppm", "poppler-utils", True), ("pdftotext", "poppler-utils", False)):
        path = shutil.which(tool)
        print(f"{tool:<8} {path or 'MISSING (' + pkg + ')'}")
        if needed and not path:
            ok = False
    try:
        import PIL  # noqa: F401
        print("Pillow   OK (contact sheets in `make png`)")
    except ImportError:
        print("Pillow   missing (optional: `make png` still writes one PNG per slide)")
    try:
        import numpy  # noqa: F401
        print("numpy    OK (`make margins`, `make fill`)")
    except ImportError:
        print("numpy    missing (optional: `make margins` and `make fill` need it)")

    if write and chosen:
        with open(write, "w") as f:
            f.write(f"# Written by scripts/doctor.py; delete to re-detect.\nPDFLATEX := {chosen}\n")
        print(f"[OK] {write}: PDFLATEX := {chosen}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
