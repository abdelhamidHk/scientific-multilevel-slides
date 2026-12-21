#!/usr/bin/env python3
"""Verify every cross-PDF GoToR link and internal GoTo destination across compiled PDFs.

With --manifest, also checks the deck tree itself: each companion deck must be
reachable (its parent links to its entry_label) and must lead back (it links to
parent_label in the parent). A deck nobody can click into is an error.

Usage: python3 scripts/check_links.py [pdf_dir] [--manifest decks.json]
"""
import json
import os
import re
import shutil
import subprocess
import sys


def find_mutool():
    for cand in (shutil.which("mutool"), "/usr/bin/mutool", "/usr/local/bin/mutool"):
        if cand and os.path.isfile(cand):
            return cand
    raise FileNotFoundError("mutool not found in PATH (install mupdf-tools).")


def mutool_grep(mutool, pdf_path):
    res = subprocess.run(
        [mutool, "show", pdf_path, "grep"],
        capture_output=True, text=True, check=True,
    )
    return res.stdout


def extract_dests(dump):
    dests = set()
    for m in re.finditer(r"/Names\s*\[(.*?)\]", dump, re.S):
        for nm in re.finditer(r"\(([^)]+)\)\s*\d+\s+0\s+R", m.group(1)):
            dests.add(nm.group(1))
    return dests


def extract_gotor(dump):
    links = []
    for line in dump.splitlines():
        if "/GoToR" in line:
            fm = re.search(r"/F\s*\(([^)]+)\)", line)
            dm = re.search(r"/D\s*\(([^)]+)\)", line)
            if fm and dm:
                links.append((fm.group(1), dm.group(1)))
    return links


def extract_internal_goto(dump):
    dests = []
    for line in dump.splitlines():
        if "/S/GoTo/" in line or ("/S/GoTo" in line and "/GoToR" not in line):
            dm = re.search(r"/D\s*\(([^)]+)\)", line)
            if dm:
                dests.append(dm.group(1))
    return dests


def check_tree(manifest_path, pdf_root, gotor_by_pdf, dests_by_pdf):
    """Each companion deck: parent -> entry_label exists, deck -> parent_label exists."""
    with open(manifest_path, encoding="utf-8") as f:
        manifest = json.load(f)
    pdf_of = {d["id"]: os.path.normpath(os.path.join(pdf_root, d["dir"], d["file"] + ".pdf"))
              for d in manifest["decks"]}
    errors = []
    for d in manifest["decks"][1:]:
        me, parent = pdf_of[d["id"]], pdf_of.get(d.get("parent_deck"))
        if parent is None or not os.path.isfile(me) or not os.path.isfile(parent):
            continue
        if d["entry_label"] not in dests_by_pdf.get(me, set()):
            errors.append(f"DECK '{d['id']}': no frame labelled '{d['entry_label']}' (decks.json entry_label)")
        if not any(t == me and dest == d["entry_label"] for t, dest in gotor_by_pdf.get(parent, [])):
            errors.append(f"UNREACHABLE: deck '{d['id']}' — '{d['parent_deck']}' has no \\linkBox{{{d['id']}}}{{{d['entry_label']}}}{{...}}")
        if not any(t == parent and dest == d["parent_label"] for t, dest in gotor_by_pdf.get(me, [])):
            errors.append(f"NO RETURN: deck '{d['id']}' never links back to {d['parent_deck']}#{d['parent_label']} (\\returnLink)")
    return errors


def main():
    args = sys.argv[1:]
    manifest = None
    if "--manifest" in args:
        i = args.index("--manifest")
        manifest = args[i + 1]
        del args[i:i + 2]
    pdf_root = args[0] if args else "pdf"
    mutool = find_mutool()

    pdfs = []
    for dirpath, _, filenames in os.walk(pdf_root):
        for fn in sorted(filenames):
            if fn.endswith(".pdf"):
                pdfs.append(os.path.join(dirpath, fn))

    if not pdfs:
        print(f"ERROR: no PDF files found under {pdf_root}", file=sys.stderr)
        sys.exit(1)

    dumps = {p: mutool_grep(mutool, p) for p in pdfs}
    dests_by_pdf = {os.path.normpath(p): extract_dests(d) for p, d in dumps.items()}

    errors = []
    total_gotor = 0
    total_goto = 0
    gotor_by_pdf = {}

    for p in sorted(pdfs):
        dump = dumps[p]
        p_norm = os.path.normpath(p)
        p_dir = os.path.dirname(p_norm)

        for target_rel, dest in extract_gotor(dump):
            total_gotor += 1
            target_path = os.path.normpath(os.path.join(p_dir, target_rel))
            gotor_by_pdf.setdefault(p_norm, []).append((target_path, dest))
            if not os.path.isfile(target_path):
                errors.append(f"BROKEN FILE: {p_norm} -> {target_rel} (resolved {target_path})")
            elif dest not in dests_by_pdf.get(target_path, set()):
                errors.append(f"BROKEN DEST: {p_norm} -> {target_rel}#{dest}")

        for dest in extract_internal_goto(dump):
            total_goto += 1
            if dest not in dests_by_pdf[p_norm]:
                errors.append(f"BROKEN INTERNAL: {p_norm}#{dest}")

    if manifest:
        errors += check_tree(manifest, pdf_root, gotor_by_pdf, dests_by_pdf)

    print(f"Checked {len(pdfs)} PDFs: {total_gotor} cross-PDF GoToR links, {total_goto} internal GoTo links"
          + (", deck tree" if manifest else "") + ".")
    if errors:
        for e in errors:
            print("  ERROR:", e)
        sys.exit(1)
    print("ALL LINKS VERIFIED OK (valid files, exact named slide destinations"
          + (", every deck reachable and returning)." if manifest else ")."))


if __name__ == "__main__":
    main()
