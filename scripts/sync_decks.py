#!/usr/bin/env python3
"""Synchronize common/decks_registry.tex, decks.mk, and missing deck wrappers from decks.json."""
import json
import os
import sys


def rel_root_for(deck_dir):
    parts = [p for p in deck_dir.replace("\\", "/").split("/") if p and p != "."]
    return "/".join([".."] * len(parts)) if parts else "."


def logo_expr(paths, heights, spacer="0.12cm"):
    chunks = []
    for idx, p in enumerate(paths):
        h = heights[min(idx, len(heights) - 1)]
        chunks.append(
            r"\IfFileExists{\sciAsset{" + p + r"}}{\includegraphics[height=" + h + r"]{\sciAsset{" + p + r"}}}{}"
        )
    return (r"\hspace{" + spacer + r"}").join(chunks)


def generate_registry(manifest):
    lines = [
        "% Auto-generated from decks.json by scripts/sync_decks.py — do not edit manually.",
    ]
    for d in manifest["decks"]:
        rel_pdf = f"{d['dir']}/{d['file']}.pdf"
        lines.append(f"\\registerDeck{{{d['id']}}}{{{rel_pdf}}}")

    logos = manifest.get("logos", {})
    left_banner = logos.get("left_banner") or []
    left_title = logos.get("left_title") or left_banner
    right_logo = logos.get("right") or ""

    if left_banner:
        lines.append("\\setLeftBannerLogos{" + logo_expr(left_banner, ["0.37cm", "0.40cm"], "0.10cm") + "}")
    else:
        lines.append("\\setLeftBannerLogos{}")

    if left_title:
        lines.append("\\setLeftTitleLogos{" + logo_expr(left_title, ["0.74cm", "0.70cm"], "0.26cm") + "}")
    else:
        lines.append("\\setLeftTitleLogos{}")

    if right_logo:
        lines.append(
            "\\setRightLogo{" + logo_expr([right_logo], ["0.44cm"]) + "}"
        )
    else:
        lines.append("\\setRightLogo{}")

    return "\n".join(lines) + "\n"


def generate_decks_mk(manifest):
    deck_targets = [f"{d['dir']}/{d['file']}" for d in manifest["decks"]]
    main_deck = manifest["decks"][0]
    lines = [
        "# Auto-generated from decks.json by scripts/sync_decks.py",
        "DECKS := \\",
    ]
    for i, t in enumerate(deck_targets):
        cont = " \\" if i < len(deck_targets) - 1 else ""
        lines.append(f"\t{t}{cont}")
    lines.append(f"MAIN_DECK_CONTENT := {main_deck['dir']}/content.tex")
    return "\n".join(lines) + "\n"


def tex_escape(s):
    """Escape plain-text LaTeX specials from decks.json titles while preserving intentional commands."""
    for ch, rep in (("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_")):
        s = s.replace("\\" + ch, "\x00" + ch).replace(ch, rep).replace("\x00" + ch, "\\" + ch)
    return s


def generate_wrapper_tex(manifest, deck):
    rroot = rel_root_for(deck["dir"])
    sty_rel = f"{rroot}/common/style_scientific.sty" if rroot != "." else "common/style_scientific.sty"
    title = deck.get("title_tex") or tex_escape(deck["title"])
    subtitle = deck.get("subtitle_tex") or tex_escape(deck.get("subtitle", ""))
    author = tex_escape(manifest.get("author", "Author Name"))
    date = tex_escape(manifest.get("date", ""))
    is_main = int(deck.get("level", 0)) == 0

    lines = [
        r"\documentclass[aspectratio=169, 10pt]{beamer}",
        r"\IfFileExists{common/style_scientific.sty}{%",
        r"  \usepackage{common/style_scientific}%",
        f"  \\def\\deckContent{{{deck['dir']}/content.tex}}%",
        r"}{%",
        f"  \\usepackage{{{sty_rel[:-4]}}}%",
        r"  \def\deckContent{content.tex}%",
        r"}",
        f"\\setStandaloneDeck{{{deck['id']}}}{{{rroot}}}",
        "",
        f"\\title{{{title}}}",
        f"\\subtitle{{{subtitle}}}",
        f"\\author{{{author}}}",
        f"\\date{{{date}}}",
        "",
        r"\begin{document}",
    ]
    if not is_main:
        pdeck = deck.get("parent_deck", manifest["decks"][0]["id"])
        plabel = deck.get("parent_label", "s0_title")
        lines.extend([
            r"\begin{frame}[plain]",
            f"  \\companionTitleBody{{{pdeck}}}{{{plabel}}}",
            r"\end{frame}",
        ])
    lines.extend([
        r"\input{\deckContent}",
        r"\end{document}",
        "",
    ])
    return "\n".join(lines)


def generate_starter_content(manifest, deck):
    pdeck = deck.get("parent_deck", manifest["decks"][0]["id"])
    plabel = deck.get("parent_label", "s0_title")
    lbl = deck.get("entry_label") or f"s{deck.get('level', 1)}_{deck['id']}"
    title_tex = deck.get("title_tex") or tex_escape(deck["title"])
    return (
        f"% ============================================================================\n"
        f"% {deck['dir']}/content.tex — {deck['title']}\n"
        f"% ============================================================================\n"
        f"\\begin{{frame}}[label={lbl}]{{{title_tex}}}\n"
        f"  {{\\returnLink{{{pdeck}}}{{{plabel}}}}}\n"
        f"  \\begin{{tikzpicture}}[remember picture, overlay]\n"
        f"    \\node[anchor=north west, draw=black!28, line width=0.6pt, fill=white,\n"
        f"          inner xsep=10pt, inner ysep=8pt, text width=14.0cm, align=left]\n"
        f"      at ([xshift=0.65cm, yshift=-1.35cm]current page.north west) {{%\n"
        f"        {{\\normalsize\\rmfamily\\bfseries\\color{{black!95}} {title_tex}}}\\\\[8pt]\n"
        f"        {{\\small Replace with concise serif equations and a geometric/architectural diagram following the 6-rule charter.}}\n"
        f"      }};\n"
        f"  \\end{{tikzpicture}}\n"
        f"\\end{{frame}}\n"
    )


def main():
    root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
    manifest_path = os.path.join(root, "decks.json")
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    os.makedirs(os.path.join(root, "common"), exist_ok=True)
    with open(os.path.join(root, "common", "decks_registry.tex"), "w", encoding="utf-8") as f:
        f.write(generate_registry(manifest))

    with open(os.path.join(root, "decks.mk"), "w", encoding="utf-8") as f:
        f.write(generate_decks_mk(manifest))

    created = []
    for d in manifest["decks"]:
        ddir = os.path.join(root, d["dir"])
        os.makedirs(ddir, exist_ok=True)
        wpath = os.path.join(ddir, d["file"] + ".tex")
        if not os.path.exists(wpath):
            with open(wpath, "w", encoding="utf-8") as f:
                f.write(generate_wrapper_tex(manifest, d))
            created.append(os.path.relpath(wpath, root))
        cpath = os.path.join(ddir, "content.tex")
        if not os.path.exists(cpath):
            with open(cpath, "w", encoding="utf-8") as f:
                f.write(generate_starter_content(manifest, d))
            created.append(os.path.relpath(cpath, root))

    print(f"[OK] Synced {len(manifest['decks'])} decks -> common/decks_registry.tex + decks.mk" + (f" (created {len(created)} files)" if created else ""))


if __name__ == "__main__":
    main()
