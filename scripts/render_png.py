#!/usr/bin/env python3
"""Render deck PDFs to PNG for visual inspection.

png/<deck_id>/p-NN.png   one image per page (default 140 dpi)
png/<deck_id>/_sheet.png contact sheet of the whole deck (needs Pillow): look at the
                         sheet first, then open only the pages that look wrong.

Usage (from the project root): python3 scripts/render_png.py [--dpi N] [deck_id ...]
"""
import glob
import json
import os
import shutil
import subprocess
import sys


def contact_sheet(files, dest, cols=3, width=560):
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return False
    thumbs = []
    for f in files:
        im = Image.open(f).convert("RGB")
        im = im.resize((width, int(im.height * width / im.width)))
        ImageDraw.Draw(im).text((6, 4), os.path.basename(f), fill=(200, 24, 24))
        thumbs.append(im)
    rows = (len(thumbs) + cols - 1) // cols
    h = thumbs[0].height
    sheet = Image.new("RGB", (cols * width + (cols - 1) * 6, rows * h + (rows - 1) * 6), (120, 120, 120))
    for i, im in enumerate(thumbs):
        sheet.paste(im, ((i % cols) * (width + 6), (i // cols) * (h + 6)))
    sheet.save(dest)
    return True


def main():
    args = sys.argv[1:]
    dpi = 140
    if "--dpi" in args:
        i = args.index("--dpi")
        dpi = int(args[i + 1])
        del args[i:i + 2]
    exe = shutil.which("pdftoppm")
    if not exe:
        sys.exit("pdftoppm not found (install poppler-utils)")
    with open("decks.json", encoding="utf-8") as f:
        manifest = json.load(f)
    decks = [d for d in manifest["decks"] if not args or d["id"] in args]
    unknown = set(args) - {d["id"] for d in manifest["decks"]}
    if unknown:
        sys.exit(f"unknown deck id(s): {', '.join(sorted(unknown))}")
    for d in decks:
        pdf = os.path.join("pdf", d["dir"], d["file"] + ".pdf")
        if not os.path.exists(pdf):
            print(f"[SKIP] {pdf} missing (run make standalone)")
            continue
        out = os.path.join("png", d["id"])
        if os.path.isdir(out):
            shutil.rmtree(out)
        os.makedirs(out)
        subprocess.run([exe, "-png", "-r", str(dpi), pdf, os.path.join(out, "p")], check=True)
        files = sorted(glob.glob(os.path.join(out, "p-*.png")))
        sheet = os.path.join(out, "_sheet.png")
        made = contact_sheet(files, sheet)
        print(f"[OK] {out}/: {len(files)} pages" + (f", sheet {sheet}" if made else ""))


if __name__ == "__main__":
    main()
