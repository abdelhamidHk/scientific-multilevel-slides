#!/usr/bin/env python3
"""Verify every cross-PDF GoToR link and internal GoTo destination across compiled PDFs."""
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


def main():
    pdf_root = sys.argv[1] if len(sys.argv) > 1 else "pdf"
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

    for p in sorted(pdfs):
        dump = dumps[p]
        p_norm = os.path.normpath(p)
        p_dir = os.path.dirname(p_norm)

        for target_rel, dest in extract_gotor(dump):
            total_gotor += 1
            target_path = os.path.normpath(os.path.join(p_dir, target_rel))
            if not os.path.isfile(target_path):
                errors.append(f"BROKEN FILE: {p_norm} -> {target_rel} (resolved {target_path})")
            elif dest not in dests_by_pdf.get(target_path, set()):
                errors.append(f"BROKEN DEST: {p_norm} -> {target_rel}#{dest}")

        for dest in extract_internal_goto(dump):
            total_goto += 1
            if dest not in dests_by_pdf[p_norm]:
                errors.append(f"BROKEN INTERNAL: {p_norm}#{dest}")

    print(f"Checked {len(pdfs)} PDFs: {total_gotor} cross-PDF GoToR links, {total_goto} internal GoTo links.")
    if errors:
        for e in errors:
            print("  ERROR:", e)
        sys.exit(1)
    print("ALL LINKS VERIFIED OK (100% valid files and exact named slide destinations).")


if __name__ == "__main__":
    main()
