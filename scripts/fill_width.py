#!/usr/bin/env python3
"""Make slides fill their width: equal side margins, figure enlarged, text slightly larger.

Works on slides made of two columns placed with
    \\begin{scope}[shift={($(current page.west)+(Xcm, Ycm)$)}]
It measures what is really printed (all steps of the slide together), then rewrites the positions and the
`zoom=` of these scopes in content.tex. Words, equations and drawings are not touched.

Usage (from the project root, after `make standalone`):
  python3 scripts/fill_width.py LABEL [LABEL ...]     fit these slides ("all": every two-column slide)
  python3 scripts/fill_width.py --report [DECK ...]   only print the free margins of every slide
Comment inside a frame:  % fill_width: skip           leave this slide alone
                         % fill_width: top=1.75       something spans the full width above y = 1.75 cm
Run it again after changing the content of a slide. Needs numpy and Pillow.
"""
import io
import json
import os
import re
import subprocess
import sys

try:
    import numpy as np
    from PIL import Image
except ImportError:
    sys.exit("fill_width.py needs numpy and Pillow (pip install numpy pillow)")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_web as bw  # noqa: E402

PAGE_W, PAGE_H = 16.0, 9.0                # cm, 16:9 Beamer page
LEFT, RIGHT, GUTTER = 0.55, 15.45, 0.70   # margins and gap between the columns, from the left edge
TOP, BOTTOM = 3.33, -3.76                 # usable height, from the middle of the page
HEADER, FOOTER = 3.52, -3.95              # what is above or below belongs to the theme
SPLIT = 6.3                               # a scope placed at x >= SPLIT is the right column
MAX_LEFT, MAX_RIGHT = 1.40, 1.12          # largest enlargement of each column
POS = re.compile(r"(shift=\{)?\(\$\(current page\.west\)\+\(\s*(-?[\d.]+)cm\s*,\s*(-?[\d.]+)cm\s*\)\$\)(?(1)\}(?:, zoom=([\d.]+))?)")


def ink(img, x0, x1, y0, y1):
    """Bounding box (left, right, bottom, top) in cm of what is printed inside these limits, or None."""
    c = PAGE_W / img.shape[1]
    a, b = int((PAGE_H / 2 - y1) / c), int((PAGE_H / 2 - y0) / c)
    l, r = max(0, int(x0 / c)), int(x1 / c)
    m = img[a:b, l:r] < 246
    xs, ys = np.where(m.any(0))[0], np.where(m.any(1))[0]
    if not len(xs):
        return None
    return (xs[0] + l) * c, (xs[-1] + 1 + l) * c, PAGE_H / 2 - (ys[-1] + 1 + a) * c, PAGE_H / 2 - (ys[0] + a) * c


def slides(manifest):
    """(deck, content.tex, label, image of all its steps) for every labelled slide but the title slides."""
    mutool, pdftoppm = bw.find_bin("mutool"), bw.find_bin("pdftoppm")
    for d in manifest["decks"]:
        pdf, tex = os.path.join("pdf", d["dir"], d["file"] + ".pdf"), os.path.join(d["dir"], "content.tex")
        if not os.path.isfile(pdf):
            sys.exit(f"{pdf} missing: run `make standalone` first")
        objs = bw.parse_objects(bw.mutool_grep(mutool, pdf))
        pids = bw.ordered_page_ids(objs)
        dests = bw.parse_named_dests(objs, {p: i + 1 for i, p in enumerate(pids)})
        labels = [f["label"] for f in bw.read_frames(tex, d) if f["label"] in dests]
        starts = [dests[lab] for lab in labels] + [len(pids) + 1]
        for lab, p0, p1 in zip(labels, starts, starts[1:]):
            if p0 == 1:
                continue
            pages = [np.array(Image.open(io.BytesIO(subprocess.run(
                [pdftoppm, "-gray", "-r", "100", "-f", str(p), "-l", str(p), pdf],
                capture_output=True, check=True).stdout))) for p in range(p0, p1)]
            yield d, tex, lab, np.min(pages, axis=0)


def frame_span(src, label):
    m = re.search(r"\\begin\{frame\}(?:<[^>]*>)?\[[^\]]*\blabel\s*=\s*" + re.escape(label) + r"\s*[,\]]", src)
    return m.start(), src.index(r"\end{frame}", m.start())


def fit(body, img, header):
    """New text of the frame, and the two enlargements; None when it has no two columns."""
    xs = [float(m.group(2)) for m in POS.finditer(body) if m.group(1)]
    if not [x for x in xs if x >= SPLIT] or not [x for x in xs if x < SPLIT]:
        return None
    cut = min(x for x in xs if x >= SPLIT) - 0.12
    fig, txt = ink(img, 0.02, cut, FOOTER, header), ink(img, cut, PAGE_W - 0.02, FOOTER, header)
    if not fig or not txt:
        return None
    (fl, fr, fb, ft), (tl, tr, tb, tt) = fig, txt
    top, room = min(header, TOP), RIGHT - LEFT - GUTTER
    st = min(MAX_RIGHT, (top - BOTTOM) / (tt - tb))
    if st > 1 and st * (tr - tl) + (fr - fl) > room:            # the text never grows at the expense of the figure
        st = max(1.0, (room - (fr - fl)) / (tr - tl))
    sf = min(MAX_LEFT, (top - BOTTOM) / (ft - fb), (room - st * (tr - tl)) / (fr - fl))
    if sf < 0.5:
        return None
    spare = max(0.0, room - st * (tr - tl) - sf * (fr - fl))     # limited by the height: spread over the three gaps
    ox = LEFT + spare / 3
    xn = ox + sf * (fr - fl) + GUTTER + spare / 3
    hf, ht = sf * (ft - fb), st * (tt - tb)
    tnew = min(tt, top) if min(tt, top) - ht >= BOTTOM else BOTTOM + ht
    cy = min(max(tnew - ht / 2, BOTTOM + hf / 2), top - hf / 2)  # figure centred on the text

    def new(m):
        x, y, z = float(m.group(2)), float(m.group(3)), float(m.group(4) or 1)
        if x >= SPLIT:
            px, py, s = xn + st * (x - tl), tnew + st * (y - tt), st
        else:
            px, py, s = ox + sf * (x - fl), cy + sf * (y - (ft + fb) / 2), sf
        at = f"($(current page.west)+({px:.2f}cm, {py:.2f}cm)$)"
        return f"shift={{{at}}}, zoom={z * s:.3f}" if m.group(1) else at

    return POS.sub(new, body), sf, st


def main():
    args = sys.argv[1:]
    with open("decks.json", encoding="utf-8") as f:
        manifest = json.load(f)
    if "--report" in args:
        only = [a for a in args if not a.startswith("--")]
        print(f"{'free margins (cm)':34s} left right   top bottom")
        for d, _, lab, img in slides(manifest):
            if only and d["id"] not in only:
                continue
            box = ink(img, 0, PAGE_W, FOOTER, HEADER)
            if box:
                l, r, b, t = box
                wide = "   <- unused width" if l + PAGE_W - r > 2.4 else ""
                print(f"{d['id'] + '/' + lab:34s} {l:4.1f} {PAGE_W - r:5.1f} {HEADER - t:5.1f} {b - FOOTER:6.1f}{wide}")
        return
    if not args:
        sys.exit("which slides? Give their labels, or `all` (make fill SLIDE=label)")
    seen = set()
    for _, tex, lab, img in slides(manifest):
        if "all" not in args and lab not in args:
            continue
        seen.add(lab)
        with open(tex, encoding="utf-8") as f:
            src = f.read()
        i, j = frame_span(src, lab)
        note = re.search(r"%\s*fill_width:\s*(skip|top\s*=\s*(-?[\d.]+))", src[i:j])
        if note and note.group(1) == "skip":
            print(f"{lab:30s} skipped (comment in the frame)")
            continue
        res = fit(src[i:j], img, float(note.group(2)) if note else HEADER)
        if res is None:
            print(f"{lab:30s} left alone: not two columns placed from (current page.west)")
            continue
        with open(tex, "w", encoding="utf-8") as f:
            f.write(src[:i] + res[0] + src[j:])
        print(f"{lab:30s} left column x{res[1]:.2f}, right column x{res[2]:.2f}")
    missing = set(args) - seen - {"all"}
    if missing:
        sys.exit(f"no such slide: {', '.join(sorted(missing))}")


if __name__ == "__main__":
    main()
