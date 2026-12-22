#!/usr/bin/env python3
"""Generate interactive vector-SVG multi-level presentation viewers driven by decks.json.

Usage:
  python3 scripts/build_web.py [decks.json] [pdf_dir] [web_dir] [single_html]

Outputs:
  1. <web_dir>/index.html + <web_dir>/slides/<deck>/pXX.svg  (ready for GitHub Pages)
  2. <single_html> (default: <web_dir>/presentations.html)   (1-file offline HTML viewer)
"""
import base64
import gzip
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from concurrent.futures import ThreadPoolExecutor


def find_bin(name):
    for cand in (shutil.which(name), f"/usr/bin/{name}", f"/usr/local/bin/{name}"):
        if cand and os.path.isfile(cand):
            return cand
    raise FileNotFoundError(f"{name} not found in PATH.")


def mutool_grep(mutool, pdf_path):
    res = subprocess.run(
        [mutool, "show", pdf_path, "grep"],
        capture_output=True, text=True, check=True,
    )
    return res.stdout


def parse_objects(dump):
    objs = {}
    for line in dump.splitlines():
        m = re.match(r"^(\d+)\s+0\s+obj\s+(.*)$", line)
        if m:
            objs[int(m.group(1))] = m.group(2)
    return objs


def ordered_page_ids(objs):
    pages_root = None
    for body in objs.values():
        if "/Type/Catalog" in body:
            pm = re.search(r"/Pages\s+(\d+)\s+0\s+R", body)
            if pm:
                pages_root = int(pm.group(1))
                break
    if pages_root is None:
        raise RuntimeError("Could not find /Type/Catalog /Pages root")

    result = []

    def walk(oid):
        body = objs.get(oid, "")
        if "/Type/Pages" in body:
            km = re.search(r"/Kids\s*\[(.*?)\]", body)
            if km:
                for kid in re.findall(r"(\d+)\s+0\s+R", km.group(1)):
                    walk(int(kid))
        elif "/Type/Page" in body:
            result.append(oid)

    walk(pages_root)
    return result


def parse_named_dests(objs, page_num_by_id):
    dests = {}
    for body in objs.values():
        for nm in re.finditer(r"/Names\s*\[(.*?)\]", body):
            for m in re.finditer(r"\(([^)]+)\)\s*(\d+)\s+0\s+R", nm.group(1)):
                name = m.group(1)
                dest_obj = objs.get(int(m.group(2)), "")
                pm = re.search(r"\[(\d+)\s+0\s+R", dest_obj)
                if pm:
                    pid = int(pm.group(1))
                    if pid in page_num_by_id:
                        dests[name] = page_num_by_id[pid]
    return dests


def parse_page_links(objs, page_ids):
    pages = []
    for pid in page_ids:
        body = objs[pid]
        mb = re.search(
            r"/MediaBox\s*\[\s*([0-9.\-]+)\s+([0-9.\-]+)\s+([0-9.\-]+)\s+([0-9.\-]+)\s*\]",
            body,
        )
        if not mb:
            raise RuntimeError(f"Missing MediaBox on page obj {pid}")
        mx0, my0, mx1, my1 = [float(x) for x in mb.groups()]
        mw, mh = mx1 - mx0, my1 - my0

        raw_links = []
        am = re.search(r"/Annots\s*\[(.*?)\]", body)
        if am:
            for aid in re.findall(r"(\d+)\s+0\s+R", am.group(1)):
                ab = objs.get(int(aid), "")
                if "/Subtype/Link" not in ab:
                    continue
                rm = re.search(
                    r"/Rect\s*\[\s*([0-9.\-]+)\s+([0-9.\-]+)\s+([0-9.\-]+)\s+([0-9.\-]+)\s*\]",
                    ab,
                )
                if not rm:
                    continue
                rx1, ry1, rx2, ry2 = [float(x) for x in rm.groups()]
                rect_pct = {
                    "l": round((rx1 - mx0) / mw * 100.0, 3),
                    "t": round((my1 - ry2) / mh * 100.0, 3),
                    "w": round((rx2 - rx1) / mw * 100.0, 3),
                    "h": round((ry2 - ry1) / mh * 100.0, 3),
                }
                if "/GoToR" in ab:
                    fm = re.search(r"/F\s*\(([^)]+)\)", ab)
                    dm = re.search(r"/D\s*\(([^)]+)\)", ab)
                    if fm and dm:
                        raw_links.append(("gotor", fm.group(1), dm.group(1), rect_pct))
                elif "/S/GoTo" in ab:
                    dm = re.search(r"/D\s*\(([^)]+)\)", ab)
                    if dm:
                        raw_links.append(("goto", None, dm.group(1), rect_pct))
        pages.append(raw_links)
    return pages


def render_svgs(pdftocairo, pdf_path, num_pages, out_dir):
    os.makedirs(out_dir, exist_ok=True)

    def one(p):
        out_svg = os.path.join(out_dir, f"p{p:02d}.svg")
        subprocess.run(
            [pdftocairo, "-svg", "-f", str(p), "-l", str(p), pdf_path, out_svg],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        return out_svg

    with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        return list(pool.map(one, range(1, num_pages + 1)))


VIEWER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "viewer")

GREEK = dict(zip("alpha beta gamma delta epsilon varepsilon zeta eta theta vartheta iota kappa lambda mu nu xi pi rho sigma tau upsilon "
                 "phi varphi chi psi omega Gamma Delta Theta Lambda Xi Pi Sigma Upsilon Phi Psi Omega".split(), "αβγδεεζηθϑικλμνξπρστυφφχψωΓΔΘΛΞΠΣΥΦΨΩ"))
SYMBOLS = {**GREEK, "nabla": "∇", "partial": "∂", "infty": "∞", "times": "×", "cdot": "·", "to": "→", "rightarrow": "→", "leftrightarrow": "↔",
           "le": "≤", "leq": "≤", "ge": "≥", "geq": "≥", "approx": "≈", "sim": "∼", "pm": "±", "ldots": "…", "dots": "…", "quad": " ", "qquad": " "}
ARG = r"\{((?:[^{}]|\{[^{}]*\})*)\}"


def title_html(tex):
    """Short HTML of a slide title. Unknown commands keep their argument and lose their name."""
    t = re.sub(r"\\(?:thinspace|,|;|:|!| )|~|\\\\", " ", tex)
    t = re.sub(r"\\([&%#_$])", lambda m: {"&": "&amp;", "_": "&#95;", "$": "&#36;"}.get(m.group(1), m.group(1)), t)
    t = re.sub(r"&(?!#?\w+;)", "&amp;", t).replace("<", "&lt;").replace(">", "&gt;")
    for _ in range(4):
        t = re.sub(r"\\(?:mathbf|textbf|boldsymbol|bm)\s*" + ARG, r"<b>\1</b>", t)
        t = re.sub(r"\\(?:emph|textit)\s*" + ARG, r"<i>\1</i>", t)
        t = re.sub(r"\\texorpdfstring\s*" + ARG + r"\s*" + ARG, r"\1", t)
        t = re.sub(r"\\(?:mbox|text|mathrm|textrm|mathcal|operatorname|overline|hat|tilde|bar|dot|vec)\s*" + ARG, r"\1", t)
    t = re.sub(r"\\([A-Za-z]+)\s?", lambda m: SYMBOLS.get(m.group(1), ""), t)

    def math(m):
        k = m.group(1)
        for mark, tag in (("_", "sub"), ("\\^", "sup")):
            k = re.sub(mark + ARG, rf"<{tag}>\1</{tag}>", k)
            k = re.sub(mark + r"([^\s{<])", rf"<{tag}>\1</{tag}>", k)
        return k
    t = re.sub(r"\$([^$]*)\$", math, t)
    return re.sub(r"\s+", " ", re.sub(r"[{}$\\]", "", t).replace("---", "—").replace("--", "–")).strip()


def read_frames(content_tex, deck):
    """Slides of a deck from its source: label, title, slide it returns to, slides it opens."""
    src = "\n".join(re.sub(r"(?<!\\)%.*$", "", line) for line in open(content_tex, encoding="utf-8").read().splitlines())
    out = []
    for body in src.split(r"\begin{frame}")[1:]:
        m = re.match(r"(?:<[^>]*>)?\s*(?:\[([^\]]*)\])?\s*(?:" + ARG + ")?", body)
        lab = re.search(r"label\s*=\s*([^,\s\]<]+)", m.group(1) or "")
        title = m.group(2) or (re.search(r"\\frametitle\s*" + ARG, body) or [None, ""])[1]
        if not lab:
            print(f"[WARN] {content_tex}: a frame without label is missing from the contents page ({title or body[:40].strip()!r})")
            continue
        html_title = title_html(title) or deck["title"]
        ret = re.search(r"\\returnLink\s*\{[^}]*\}\s*\{([^}]*)\}", body)
        out.append({"label": lab.group(1), "deck": deck["id"], "html": html_title, "text": html.unescape(re.sub(r"<[^>]*>", "", html_title)),
                    "parent": ret.group(1) if ret else deck.get("parent_label"),
                    "opens": re.findall(r"\\linkBox\s*\{[^}]*\}\s*\{([^}]*)\}", body)})
    return out


def slide_words(pdf, first, last):
    """Words printed on a slide, for the search field of the contents page (accents removed)."""
    exe = shutil.which("pdftotext")
    if not exe:
        return ""
    txt = subprocess.run([exe, "-f", str(first), "-l", str(last), pdf, "-"], capture_output=True, text=True, errors="replace").stdout
    txt = "".join(c for c in unicodedata.normalize("NFKD", txt.lower()) if not unicodedata.combining(c))
    return " ".join(dict.fromkeys(re.findall(r"[^\W\d_][\w-]{2,}", txt)))


def contents_tree(frames, order):
    """Main slides, each with the slides it opens below it: the same tree as the clicks and the return icons."""
    known = {f["label"] for f in frames if f["deck"] != order[0] or f["page"] > 1}
    reached = set()

    def node(f):
        reached.add(f["label"])
        kids = [g for g in frames if g["parent"] == f["label"] and g["label"] not in reached and g["deck"] != order[0]]
        first = {}   # decks in the order in which the slide opens them, then pages in order
        for g in kids:
            at = f["opens"].index(g["label"]) if g["label"] in f["opens"] else 999
            first[g["deck"]] = min(first.get(g["deck"], 999), at)
        kids.sort(key=lambda g: (first[g["deck"]], order.index(g["deck"]), g["page"]))
        return {k: f[k] for k in ("deck", "page", "html", "text", "words")} | {"kids": [node(g) for g in kids]}

    tree = [node(f) for f in frames if f["deck"] == order[0] and f["page"] > 1]
    # a slide that returns to an unknown slide is still listed, as a column of its own
    for f in frames:
        if f["deck"] != order[0] and f["label"] not in reached and f["parent"] not in known:
            print(f"[WARN] slide '{f['label']}' returns to no known slide: listed on its own in the contents page")
            tree.append(node(f))
    lost = [f["label"] for f in frames if f["label"] not in reached and not (f["deck"] == order[0] and f["page"] == 1)]
    if lost:
        raise RuntimeError(f"slides missing from the contents page (circular \\returnLink?): {', '.join(lost)}")
    return tree


def viewer_html(manifest, data):
    page = open(os.path.join(VIEWER, "viewer.html"), encoding="utf-8").read()
    for key, font in (("__FONT_SERIF__", "serif-bold.woff2"), ("__FONT_SANS__", "sans.woff2")):
        page = page.replace(key, base64.b64encode(open(os.path.join(VIEWER, font), "rb").read()).decode("ascii"))
    page = page.replace("__LANG__", html.escape(manifest.get("lang") or "en"))
    page = page.replace("__PAGE_TITLE__", html.escape(manifest.get("short_title") or manifest.get("title") or "Interactive Presentations"))
    page = page.replace("__DL_NAME__", html.escape(manifest.get("download_filename") or "presentations.html"))
    return page.replace("__DATA_JSON__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))


def main():
    manifest_path = sys.argv[1] if len(sys.argv) > 1 else "decks.json"
    pdf_root = os.path.normpath(sys.argv[2] if len(sys.argv) > 2 else "pdf")
    web_root = os.path.normpath(sys.argv[3] if len(sys.argv) > 3 else "web")
    single_html = os.path.normpath(sys.argv[4] if len(sys.argv) > 4 else os.path.join(web_root, "presentations.html"))

    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    root = os.path.dirname(os.path.abspath(manifest_path))
    deck_entries = manifest["decks"]

    mutool = find_bin("mutool")
    pdftocairo = find_bin("pdftocairo")

    if os.path.isdir(web_root):
        shutil.rmtree(web_root)
    os.makedirs(web_root, exist_ok=True)

    path_to_id = {}
    parsed = {}
    for entry in deck_entries:
        deck_id = entry["id"]
        rel_pdf = os.path.join(entry["dir"], entry["file"] + ".pdf")
        full_pdf = os.path.normpath(os.path.join(pdf_root, rel_pdf))
        if not os.path.isfile(full_pdf):
            raise FileNotFoundError(f"Missing standalone PDF: {full_pdf}")
        path_to_id[full_pdf] = deck_id
        objs = parse_objects(mutool_grep(mutool, full_pdf))
        pids = ordered_page_ids(objs)
        page_num_by_id = {pid: i + 1 for i, pid in enumerate(pids)}
        dests = parse_named_dests(objs, page_num_by_id)
        raw_pages = parse_page_links(objs, pids)
        parsed[deck_id] = {
            "full_pdf": full_pdf,
            "level": int(entry.get("level", 0)),
            "title": entry["title"],
            "num_pages": len(pids),
            "dests": dests,
            "raw_pages": raw_pages,
        }

    decks_folder = {}
    decks_single = {}
    all_frames = []
    total_slides = 0
    total_links = 0

    for entry in deck_entries:
        deck_id = entry["id"]
        info = parsed[deck_id]
        svg_dir = os.path.join(web_root, "slides", deck_id)
        svg_files = render_svgs(pdftocairo, info["full_pdf"], info["num_pages"], svg_dir)
        cur_dir = os.path.dirname(info["full_pdf"])
        pages_folder = []
        pages_single = []
        for idx, raw_links in enumerate(info["raw_pages"]):
            resolved = []
            for kind, rel_file, dest_name, rect in raw_links:
                if kind == "gotor":
                    tgt_path = os.path.normpath(os.path.join(cur_dir, rel_file))
                    tgt_id = path_to_id.get(tgt_path)
                    if tgt_id is None:
                        raise RuntimeError(f"Unknown GoToR target {rel_file} in {deck_id}")
                else:
                    tgt_id = deck_id
                tgt_page = parsed[tgt_id]["dests"].get(dest_name)
                if tgt_page is None:
                    raise RuntimeError(f"Unresolved destination {tgt_id}#{dest_name} from {deck_id} p.{idx+1}")
                resolved.append({
                    "deck": tgt_id,
                    "page": tgt_page,
                    "l": rect["l"], "t": rect["t"], "w": rect["w"], "h": rect["h"],
                })
                total_links += 1

            with open(svg_files[idx], "rb") as sf:
                svg_bytes = sf.read()
            gz_b64 = base64.b64encode(gzip.compress(svg_bytes, compresslevel=9)).decode("ascii")
            pages_folder.append({
                # version = content hash: a browser never shows the cached image of an older slide
                "svg": f"slides/{deck_id}/{os.path.basename(svg_files[idx])}?v={hashlib.sha1(svg_bytes).hexdigest()[:10]}",
                "links": resolved,
            })
            pages_single.append({
                "key": f"{deck_id}/{idx+1}",
                "gz": gz_b64,
                "links": resolved,
            })
            total_slides += 1

        frames = read_frames(os.path.join(root, entry["dir"], "content.tex"), entry)
        frames = [{**f, "page": info["dests"][f["label"]]} for f in frames if f["label"] in info["dests"]]
        for f, g in zip(frames, frames[1:] + [None]):
            f["words"] = slide_words(info["full_pdf"], f["page"], g["page"] - 1 if g else info["num_pages"])
        all_frames += frames
        heads = [{"page": f["page"], "text": f["text"]} for f in frames]
        if not heads or heads[0]["page"] > 1:
            heads.insert(0, {"page": 1, "text": info["title"]})
        head = {"title": info["title"], "level": info["level"], "frames": heads}
        decks_folder[deck_id] = {**head, "pages": pages_folder}
        decks_single[deck_id] = {**head, "pages": pages_single}

    order = [entry["id"] for entry in deck_entries]
    tree = contents_tree(all_frames, order)
    folder_index = os.path.join(web_root, "index.html")
    with open(folder_index, "w", encoding="utf-8") as f:
        f.write(viewer_html(manifest, {"order": order, "tree": tree, "decks": decks_folder, "downloadable": True}))

    with open(os.path.join(web_root, ".nojekyll"), "w", encoding="utf-8") as f:
        f.write("")

    os.makedirs(os.path.dirname(os.path.abspath(single_html)), exist_ok=True)
    with open(single_html, "w", encoding="utf-8") as f:
        f.write(viewer_html(manifest, {"order": order, "tree": tree, "decks": decks_single, "downloadable": False}))

    sz_mb = os.path.getsize(single_html) / (1024 * 1024)
    print(f"[OK] {single_html} ({sz_mb:.2f} MB single-file) + {folder_index}: {len(deck_entries)} decks, {total_slides} SVG slides, {total_links} interactive links.")


if __name__ == "__main__":
    main()
