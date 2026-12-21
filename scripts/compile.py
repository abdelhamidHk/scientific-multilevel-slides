#!/usr/bin/env python3
"""Compile one deck wrapper with pdflatex, rerunning until cross-references settle.

On failure, prints the first LaTeX error with its file:line and context instead of a
bare make error. On success, lists Overfull/Underfull boxes with their source lines.

Usage (from the project root):
  python3 scripts/compile.py <path/to/deck.tex> <build_dir>
Environment: PDFLATEX (default: pdflatex)
"""
import os
import re
import subprocess
import sys

MAX_PASSES = 4


def first_error(log_text):
    lines = log_text.splitlines()
    for i, line in enumerate(lines):
        if line.startswith("!") or re.match(r"^[^:\s]+\.(tex|sty|cls):\d+: ", line):
            block = []
            for l in lines[i:i + 12]:
                if l.startswith("Here is how much"):
                    break
                block.append(l)
            return "\n".join(block)
    return "\n".join(lines[-25:])


def box_warnings(log_text):
    out = []
    for m in re.finditer(r"^((?:Overfull|Underfull) \\[hv]box .*?)$", log_text, re.M):
        out.append(m.group(1).strip())
    return out


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    tex = os.path.abspath(sys.argv[1])
    build = os.path.abspath(sys.argv[2])
    os.makedirs(build, exist_ok=True)
    pdflatex = os.environ.get("PDFLATEX", "pdflatex")
    name = os.path.splitext(os.path.basename(tex))[0]
    log_path = os.path.join(build, name + ".log")
    cmd = [pdflatex, "-interaction=nonstopmode", "-halt-on-error", "-file-line-error",
           f"-output-directory={build}", os.path.basename(tex)]

    # The theme is found through TEXINPUTS, so \usepackage{style_scientific} carries no
    # path and LaTeX does not warn that the requested and provided names differ.
    env = dict(os.environ)
    env["TEXINPUTS"] = os.path.join(os.getcwd(), "common") + "//" + os.pathsep + env.get("TEXINPUTS", "")

    log_text = ""
    for npass in range(1, MAX_PASSES + 1):
        try:
            res = subprocess.run(cmd, cwd=os.path.dirname(tex), env=env, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT, text=True, errors="replace")
        except FileNotFoundError:
            sys.exit(f"[FAIL] {pdflatex} not found. Run `make doctor`.")
        log_text = open(log_path, encoding="latin-1").read() if os.path.exists(log_path) else res.stdout
        if res.returncode != 0:
            print(f"[FAIL] {os.path.relpath(tex)} (pass {npass})", file=sys.stderr)
            print(first_error(log_text), file=sys.stderr)
            print(f"       full log: {os.path.relpath(log_path)}", file=sys.stderr)
            if "mktexfmt" in res.stdout or "Can't locate" in res.stdout:
                print("       This pdflatex is broken (format file). Run `make doctor`.", file=sys.stderr)
            sys.exit(1)
        if npass >= 2 and "Rerun to get" not in log_text and "Label(s) may have changed" not in log_text:
            break
    else:
        print(f"[WARN] {os.path.relpath(tex)}: references still unsettled after {MAX_PASSES} passes", file=sys.stderr)

    for w in box_warnings(log_text):
        print(f"[WARN] {os.path.relpath(tex)}: {w}", file=sys.stderr)


if __name__ == "__main__":
    main()
