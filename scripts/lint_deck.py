#!/usr/bin/env python3
"""Charter lint: turns the checkable rules of CHARTER.md into errors and warnings.

ERROR (exit 1): Overfull boxes, duplicate frame labels (the bundle breaks),
  \\alt<> inside TikZ options, \\linkBox inside a scaled scope (hotspot misplaced),
  "Level N" printed on a slide.
WARN: Underfull boxes, slides over the word budget, code font or escaped
  underscores in slide text (code identifiers), named colors outside the palette,
  companion frames without \\returnLink.
--strict turns warnings into errors.

Usage (from the project root, after `make standalone`):
  python3 scripts/lint_deck.py [--strict] [--words N] [deck_id ...]
"""
import json
import os
import re
import shutil
import subprocess
import sys

NAMED_COLORS = r"(?:red|blue|green|cyan|magenta|yellow|orange|purple|violet|brown|teal|lime|pink|olive)"
COLOR_RE = re.compile(r"(?:\b(?:draw|fill|color|text)\s*=\s*|\\color\{|\\textcolor\{)" + NAMED_COLORS + r"\b")


def strip_comments(src):
    return "\n".join(re.sub(r"(?<!\\)%.*$", "", line) for line in src.splitlines())


def line_of(src, pos):
    return src.count("\n", 0, pos) + 1


def lint_source(deck, path, is_companion, out):
    with open(path, encoding="utf-8") as f:
        src = strip_comments(f.read())
    rel = os.path.relpath(path)

    for m in re.finditer(r"\[[^\]\n]*\\(?:alt|only|uncover)<", src):
        out["err"].append(f"{rel}:{line_of(src, m.start())}: overlay command inside TikZ options; "
                          r"define per-overlay macros with \only<k>{\def\op{..}} at the top of the frame")
    text_only = re.sub(r"\$[^$]*\$", "", src)
    for m in re.finditer(r"\bLevel\s*[0-9]\b", text_only):
        out["err"].append(f"{rel}:{line_of(text_only, m.start())}: 'Level N' printed on a slide (charter: navigation is the click, not a label)")
    for m in re.finditer(r"\\texttt\{|[A-Za-z]\\_[A-Za-z]", text_only):
        out["warn"].append(f"{rel}:{line_of(text_only, m.start())}: code-like text ({m.group(0)}); use literature terminology")
    for m in COLOR_RE.finditer(src):
        out["warn"].append(f"{rel}:{line_of(src, m.start())}: named color '{m.group(0)}'; use black!NN, FocusRed (or Steel/Ochre on a two-solver diagram)")

    # \linkBox inside a scaled scope/tikzpicture: the hotspot rectangle is scaled wrongly.
    stack = []
    for m in re.finditer(r"\\begin\{(scope|tikzpicture)\}(\[[^\]]*\])?|\\end\{(scope|tikzpicture)\}|\\linkBox\b", src):
        tok = m.group(0)
        if tok.startswith("\\begin"):
            stack.append(bool(re.search(r"\b(?:scale|zoom)\s*=", m.group(2) or "")))
        elif tok.startswith("\\end"):
            if stack:
                stack.pop()
        elif any(stack):
            out["err"].append(f"{rel}:{line_of(src, m.start())}: \\linkBox inside a scaled scope; move it right before \\end{{tikzpicture}}")

    if is_companion:
        frames = [m for m in re.finditer(r"\\begin\{frame\}(\[[^\]]*\])?", src) if "plain" not in (m.group(1) or "")]
        nret = len(re.findall(r"\\returnLink\{", src))
        if frames and nret < len(frames):
            out["warn"].append(f"{rel}: {len(frames)} frames but {nret} \\returnLink; "
                               "every companion frame should carry the return icon")
    return re.findall(r"\\begin\{frame\}\[[^\]]*\blabel=([^,\]\s]+)", src)


def lint_log(path, out):
    if not os.path.exists(path):
        out["warn"].append(f"{os.path.relpath(path)}: no log (run `make standalone` first)")
        return
    text = open(path, encoding="latin-1").read()
    for m in re.finditer(r"^(Overfull|Underfull) (\\[hv]box .*?)$", text, re.M):
        (out["err"] if m.group(1) == "Overfull" else out["warn"]).append(f"{os.path.relpath(path)}: {m.group(1)} {m.group(2)}")


def lint_words(deck_id, pdf, limit, out):
    exe = shutil.which("pdftotext")
    if not exe or not os.path.exists(pdf):
        return
    res = subprocess.run([exe, "-layout", pdf, "-"], capture_output=True, text=True, errors="replace")
    for i, page in enumerate(res.stdout.split("\f"), start=1):
        lines = [l for l in page.splitlines() if not re.match(r"^\s*\d+\s*$", l) and not re.match(r"^\s*\d+:\s", l)]
        n = len(re.findall(r"[A-Za-zÀ-ÿ]{2,}", "\n".join(lines)))
        if n > limit:
            out["warn"].append(f"{deck_id} page {i}: ~{n} words (budget {limit}); move detail to a companion deck")


def main():
    args = sys.argv[1:]
    strict = "--strict" in args
    limit = 40
    if "--words" in args:
        i = args.index("--words")
        limit = int(args[i + 1])
        del args[i:i + 2]
    only = [a for a in args if not a.startswith("--")]

    with open("decks.json", encoding="utf-8") as f:
        manifest = json.load(f)
    out = {"err": [], "warn": []}
    labels = {}
    for idx, d in enumerate(manifest["decks"]):
        if only and d["id"] not in only:
            continue
        content = os.path.join(d["dir"], "content.tex")
        if os.path.exists(content):
            for lab in lint_source(d, content, idx > 0, out):
                labels.setdefault(lab, []).append(d["id"])
        lint_log(os.path.join("build", d["dir"], d["file"] + ".log"), out)
        lint_words(d["id"], os.path.join("pdf", d["dir"], d["file"] + ".pdf"), limit, out)
    for lab, owners in labels.items():
        if len(owners) > 1:
            out["err"].append(f"frame label '{lab}' used in several decks ({', '.join(owners)}); the bundle main.pdf needs unique labels")

    for w in out["warn"]:
        print("  WARN: ", w)
    for e in out["err"]:
        print("  ERROR:", e)
    failed = out["err"] or (strict and out["warn"])
    print(f"Charter lint: {len(out['err'])} error(s), {len(out['warn'])} warning(s)" + (" [strict]" if strict else ""))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
