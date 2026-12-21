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
import html
import json
import os
import re
import shutil
import subprocess
import sys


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
    svg_files = []
    for p in range(1, num_pages + 1):
        out_svg = os.path.join(out_dir, f"p{p:02d}.svg")
        subprocess.run(
            [pdftocairo, "-svg", "-f", str(p), "-l", str(p), pdf_path, out_svg],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        svg_files.append(out_svg)
    return svg_files


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__PAGE_TITLE__</title>
<style>
  :root {
    --bg: #0d1520;
    --panel: rgba(15, 28, 44, 0.96);
    --bar: rgba(15, 28, 44, 0.92);
    --border: rgba(255, 255, 255, 0.14);
    --text: #f1f5f9;
    --muted: #94a3b8;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 100%; height: 100%; overflow: hidden;
    background: var(--bg); color: var(--text);
    font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
    user-select: none;
  }
  #stage {
    position: fixed; inset: 0;
    display: flex; align-items: center; justify-content: center;
  }
  #slide-wrap {
    position: relative;
    width: min(100vw, calc(100vh * 16 / 9));
    height: min(100vh, calc(100vw * 9 / 16));
    background: #ffffff;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.65);
    overflow: hidden;
  }
  #slide-img {
    display: block; width: 100%; height: 100%;
    object-fit: contain; pointer-events: none;
  }
  #hotspots { position: absolute; inset: 0; }
  .hotspot {
    position: absolute; display: block; cursor: pointer;
    border-radius: 4px;
    transition: background 0.12s ease, box-shadow 0.12s ease;
  }
  .hotspot:hover {
    background: rgba(200, 24, 24, 0.045);
    box-shadow: 0 0 0 1.8px rgba(200, 24, 24, 0.55);
  }
  #back-chip {
    position: fixed; top: 12px; left: 14px;
    background: rgba(15, 23, 42, 0.82); backdrop-filter: blur(8px);
    color: #f8fafc; border: 1px solid rgba(255,255,255,0.18);
    border-radius: 999px; padding: 5px 12px; font-size: 12.5px; font-weight: 600;
    cursor: pointer; z-index: 35; display: none;
    box-shadow: 0 4px 16px rgba(0,0,0,0.35);
    transition: opacity 0.2s, background 0.15s;
  }
  #back-chip:hover { background: rgba(200, 24, 24, 0.92); border-color: rgba(255,255,255,0.35); }
  #back-chip.shown { display: inline-flex; align-items: center; gap: 5px; }

  #hud {
    position: fixed; left: 50%; bottom: 14px; transform: translateX(-50%);
    display: flex; align-items: center; gap: 8px; padding: 6px 12px;
    background: var(--bar); border: 1px solid var(--border); border-radius: 999px;
    backdrop-filter: blur(8px); box-shadow: 0 8px 28px rgba(0,0,0,0.45);
    font-size: 13px; opacity: 0.22; transition: opacity 0.2s ease; z-index: 25;
  }
  #hud:hover, #hud.visible { opacity: 1; }
  #hud button {
    background: rgba(255,255,255,0.09); color: var(--text);
    border: 1px solid rgba(255,255,255,0.16); border-radius: 6px;
    padding: 4px 9px; font-size: 12.5px; cursor: pointer; white-space: nowrap;
  }
  #hud button:hover { background: rgba(255,255,255,0.18); }
  #hud button:disabled { opacity: 0.35; cursor: default; }
  #deck-badge {
    display: flex; align-items: center; gap: 6px;
    font-size: 12.5px; font-weight: 600; padding: 3px 8px; border-radius: 6px;
    background: rgba(255,255,255,0.07); cursor: pointer; white-space: nowrap;
  }
  #deck-badge:hover { background: rgba(255,255,255,0.15); }
  .lvl-dot { width: 9px; height: 9px; border-radius: 50%; flex-shrink: 0; }
  #counter {
    min-width: 46px; text-align: center; font-variant-numeric: tabular-nums;
    font-weight: 600; color: #e2e8f0;
  }

  #drawer-backdrop {
    position: fixed; inset: 0; background: rgba(0,0,0,0.45);
    display: none; z-index: 30;
  }
  #drawer-backdrop.open { display: block; }
  #drawer {
    position: fixed; top: 0; left: 0; bottom: 0; width: min(360px, 88vw);
    background: var(--panel); border-right: 1px solid var(--border);
    padding: 18px 16px; overflow-y: auto;
    transform: translateX(-102%); transition: transform 0.2s ease; z-index: 35;
  }
  #drawer.open { transform: translateX(0); }
  #drawer h2 { font-size: 15px; margin-bottom: 12px; color: #fff; display: flex; justify-content: space-between; align-items: center; }
  #drawer .grp { margin-top: 12px; margin-bottom: 6px; font-size: 11px; text-transform: uppercase; letter-spacing: 0.08em; color: var(--muted); font-weight: 700; }
  .deck-item {
    display: flex; align-items: center; justify-content: space-between; gap: 8px;
    padding: 8px 10px; border-radius: 7px; cursor: pointer;
    margin-bottom: 4px; font-size: 13px; color: var(--text);
    border: 1px solid transparent;
  }
  .deck-item:hover { background: rgba(255,255,255,0.08); }
  .deck-item.active { background: rgba(200,24,24,0.22); border-color: rgba(200,24,24,0.55); font-weight: 600; }
  .deck-item .left { display: flex; align-items: center; gap: 8px; }
  .deck-item .cnt { font-size: 11.5px; color: var(--muted); }

  #help {
    position: fixed; top: 12px; right: 14px;
    background: var(--bar); border: 1px solid var(--border);
    padding: 5px 10px; border-radius: 7px; font-size: 11.5px; color: var(--muted);
    opacity: 0; transition: opacity 0.25s ease; pointer-events: none; z-index: 20;
  }
  #help.visible { opacity: 0.92; }
</style>
</head>
<body>
<div id="stage">
  <div id="slide-wrap">
    <img id="slide-img" alt="Slide">
    <div id="hotspots"></div>
  </div>
</div>

<button id="back-chip" title="Return to previous slide (Esc / Backspace)">&larr; Back</button>
<div id="help">Keys: &larr;/&rarr; slides &middot; Click any block to drill down &middot; Esc / Backspace: return &middot; M: map &middot; F: fullscreen</div>

<div id="drawer-backdrop"></div>
<aside id="drawer">
  <h2>Presentation Map <button id="btn-close-drawer" style="background:none;border:none;color:#cbd5e1;font-size:18px;cursor:pointer;">&times;</button></h2>
  <div id="drawer-list"></div>
</aside>

<div id="hud">
  <div id="deck-badge" title="Open presentation map (M)">
    <span id="lvl-dot" class="lvl-dot"></span>
    <span id="deck-name">Overview</span>
  </div>
  <button id="btn-back" title="Return to previous slide (Esc / Backspace)">&larr; Back</button>
  <button id="btn-prev" title="Previous slide (&larr;)">&lsaquo;</button>
  <span id="counter">1 / 1</span>
  <button id="btn-next" title="Next slide (&rarr;)">&rsaquo;</button>
  <button id="btn-fs" title="Fullscreen (F)">Fullscreen</button>
  <a id="btn-dl" href="presentations.html" download="__DL_NAME__" title="Download standalone offline viewer (single file)" style="display:none;text-decoration:none;background:rgba(16,185,129,0.22);color:#d1fae5;border:1px solid rgba(16,185,129,0.5);border-radius:6px;padding:4px 9px;font-size:12.5px;white-space:nowrap;">&darr; Offline</a>
</div>

<script>
const DATA = __DATA_JSON__;

const img = document.getElementById('slide-img');
const hotspots = document.getElementById('hotspots');
const deckBadge = document.getElementById('deck-badge');
const deckName = document.getElementById('deck-name');
const counter = document.getElementById('counter');
const btnBack = document.getElementById('btn-back');
const backChip = document.getElementById('back-chip');
const btnPrev = document.getElementById('btn-prev');
const btnNext = document.getElementById('btn-next');
const btnFs = document.getElementById('btn-fs');
const btnDl = document.getElementById('btn-dl');
if (DATA.downloadable) btnDl.style.display = 'inline-block';
const lvlDot = document.getElementById('lvl-dot');
const hud = document.getElementById('hud');
const help = document.getElementById('help');
const drawer = document.getElementById('drawer');
const backdrop = document.getElementById('drawer-backdrop');
const drawerList = document.getElementById('drawer-list');
const btnCloseDrawer = document.getElementById('btn-close-drawer');

// Same restraint as the slides: grey by depth, red only for the active deck (CSS).
const LEVEL_COLORS = ['#f1f5f9', '#94a3b8', '#64748b', '#475569'];
function levelName(lvl) {
  return lvl === 0 ? 'Main talk' : `Depth ${lvl}`;
}

const svgUrlCache = new Map();
async function resolveSlideUrl(slide) {
  if (slide.svg) return slide.svg;
  const key = slide.key;
  if (svgUrlCache.has(key)) return svgUrlCache.get(key);
  const bin = atob(slide.gz);
  const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
  const buf = await new Response(stream).arrayBuffer();
  const url = URL.createObjectURL(new Blob([buf], { type: 'image/svg+xml' }));
  svgUrlCache.set(key, url);
  return url;
}

function renderDrawer() {
  drawerList.innerHTML = '';
  const levels = [...new Set(DATA.order.map(id => DATA.decks[id].level))].sort((a, b) => a - b);
  for (const lvl of levels) {
    const ids = DATA.order.filter(id => DATA.decks[id].level === lvl);
    if (!ids.length) continue;
    const h = document.createElement('div');
    h.className = 'grp';
    h.textContent = levelName(lvl);
    drawerList.appendChild(h);
    for (const id of ids) {
      const d = DATA.decks[id];
      const item = document.createElement('div');
      item.className = 'deck-item' + (id === curDeck ? ' active' : '');
      const col = LEVEL_COLORS[lvl % LEVEL_COLORS.length];
      item.innerHTML = `<span class="left"><span class="lvl-dot" style="background:${col}"></span><span class="ttl"></span></span><span class="cnt">${d.pages.length}</span>`;
      item.querySelector('.ttl').textContent = d.title;
      item.addEventListener('click', () => { closeDrawer(); show(id, 1, true, true); });
      drawerList.appendChild(item);
    }
  }
}

function openDrawer() { renderDrawer(); drawer.classList.add('open'); backdrop.classList.add('open'); }
function closeDrawer() { drawer.classList.remove('open'); backdrop.classList.remove('open'); }

let curDeck = DATA.order[0];
let curPage = 1;
const backStack = [];
let renderSeq = 0;

async function show(deckId, pageNum, pushHistory = true, updateHash = true) {
  const deck = DATA.decks[deckId];
  if (!deck) return;
  const p = Math.max(1, Math.min(deck.pages.length, pageNum));
  if (pushHistory && (deckId !== curDeck || p !== curPage)) {
    backStack.push({ deck: curDeck, page: curPage });
  }
  curDeck = deckId;
  curPage = p;
  const seq = ++renderSeq;

  const slide = deck.pages[p - 1];
  const url = await resolveSlideUrl(slide);
  if (seq !== renderSeq) return;

  img.src = url;
  deckName.textContent = deck.title;
  counter.textContent = `${p} / ${deck.pages.length}`;
  lvlDot.style.background = LEVEL_COLORS[deck.level % LEVEL_COLORS.length];
  document.title = `${deck.title} (${p}/${deck.pages.length})`;

  btnBack.disabled = backStack.length === 0;
  backChip.classList.toggle('shown', backStack.length > 0);
  if (backStack.length > 0) {
    const prev = backStack[backStack.length - 1];
    const pDeck = DATA.decks[prev.deck];
    backChip.title = `Return to ${pDeck ? pDeck.title : prev.deck} (Esc / Backspace)`;
  }
  btnPrev.disabled = p <= 1;
  btnNext.disabled = p >= deck.pages.length;

  hotspots.innerHTML = '';
  for (const lk of slide.links) {
    const a = document.createElement('a');
    a.className = 'hotspot';
    a.href = `#${lk.deck}/${lk.page}`;
    a.style.left = lk.l + '%';
    a.style.top = lk.t + '%';
    a.style.width = lk.w + '%';
    a.style.height = lk.h + '%';
    const tgt = DATA.decks[lk.deck];
    a.title = tgt ? `${tgt.title} — slide ${lk.page}` : `${lk.deck} #${lk.page}`;
    a.addEventListener('click', (e) => {
      e.preventDefault();
      show(lk.deck, lk.page, true, true);
    });
    hotspots.appendChild(a);
  }

  if (p < deck.pages.length) resolveSlideUrl(deck.pages[p]);
  if (p > 1) resolveSlideUrl(deck.pages[p - 2]);

  if (updateHash) {
    const h = `#${deckId}/${p}`;
    // A drill-down gets its own history entry so the browser Back button returns too.
    if (location.hash !== h) {
      if (pushHistory) history.pushState(null, '', h);
      else history.replaceState(null, '', h);
    }
  }
}

function goBack() {
  if (backStack.length === 0) return;
  const prev = backStack.pop();
  show(prev.deck, prev.page, false, true);
}

deckBadge.addEventListener('click', () => drawer.classList.contains('open') ? closeDrawer() : openDrawer());
backdrop.addEventListener('click', closeDrawer);
btnCloseDrawer.addEventListener('click', closeDrawer);
btnBack.addEventListener('click', goBack);
backChip.addEventListener('click', goBack);
btnPrev.addEventListener('click', () => show(curDeck, curPage - 1, false, true));
btnNext.addEventListener('click', () => show(curDeck, curPage + 1, false, true));
btnFs.addEventListener('click', () => {
  if (!document.fullscreenElement) document.documentElement.requestFullscreen?.();
  else document.exitFullscreen?.();
});

document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') {
    if (drawer.classList.contains('open')) { closeDrawer(); return; }
    if (backStack.length > 0) { e.preventDefault(); goBack(); return; }
  }
  if (e.key === 'ArrowRight' || e.key === 'PageDown' || e.key === ' ') {
    e.preventDefault(); show(curDeck, curPage + 1, false, true);
  } else if (e.key === 'ArrowLeft' || e.key === 'PageUp') {
    e.preventDefault(); show(curDeck, curPage - 1, false, true);
  } else if (e.key === 'Home') {
    e.preventDefault(); show(curDeck, 1, false, true);
  } else if (e.key === 'End') {
    e.preventDefault(); show(curDeck, DATA.decks[curDeck].pages.length, false, true);
  } else if (e.key === 'Backspace' || (e.altKey && e.key === 'ArrowLeft')) {
    e.preventDefault(); goBack();
  } else if (e.key === 'f' || e.key === 'F') {
    e.preventDefault(); btnFs.click();
  } else if (e.key === 'm' || e.key === 'M') {
    e.preventDefault(); drawer.classList.contains('open') ? closeDrawer() : openDrawer();
  }
});

let hudTimer = null;
document.addEventListener('mousemove', () => {
  hud.classList.add('visible');
  help.classList.add('visible');
  clearTimeout(hudTimer);
  hudTimer = setTimeout(() => {
    hud.classList.remove('visible');
    help.classList.remove('visible');
  }, 2400);
});

function loadFromHash() {
  const m = location.hash.match(/^#([a-z0-9_]+)\/(\d+)$/i);
  if (m && DATA.decks[m[1]]) show(m[1], parseInt(m[2], 10), false, false);
  else show(DATA.order[0], 1, false, true);
}
window.addEventListener('hashchange', loadFromHash);
window.addEventListener('popstate', () => {
  if (backStack.length) backStack.pop();
  loadFromHash();
});

// Tablet / phone: swipe left or right to change slide.
let touchX = null;
document.addEventListener('touchstart', (e) => { touchX = e.changedTouches[0].clientX; }, { passive: true });
document.addEventListener('touchend', (e) => {
  if (touchX === null) return;
  const dx = e.changedTouches[0].clientX - touchX;
  touchX = null;
  if (Math.abs(dx) > 50) show(curDeck, curPage + (dx < 0 ? 1 : -1), false, true);
}, { passive: true });

loadFromHash();
</script>
</body>
</html>
"""


def main():
    manifest_path = sys.argv[1] if len(sys.argv) > 1 else "decks.json"
    pdf_root = os.path.normpath(sys.argv[2] if len(sys.argv) > 2 else "pdf")
    web_root = os.path.normpath(sys.argv[3] if len(sys.argv) > 3 else "web")
    single_html = os.path.normpath(sys.argv[4] if len(sys.argv) > 4 else os.path.join(web_root, "presentations.html"))

    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    deck_entries = manifest["decks"]
    page_title = html.escape(manifest.get("short_title") or manifest.get("title") or "Interactive Presentations")
    dl_name = html.escape(manifest.get("download_filename") or "presentations.html")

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
                "svg": f"slides/{deck_id}/{os.path.basename(svg_files[idx])}",
                "links": resolved,
            })
            pages_single.append({
                "key": f"{deck_id}/{idx+1}",
                "gz": gz_b64,
                "links": resolved,
            })
            total_slides += 1

        decks_folder[deck_id] = {"title": info["title"], "level": info["level"], "pages": pages_folder}
        decks_single[deck_id] = {"title": info["title"], "level": info["level"], "pages": pages_single}

    order = [entry["id"] for entry in deck_entries]
    base_html = HTML_TEMPLATE.replace("__PAGE_TITLE__", page_title).replace("__DL_NAME__", dl_name)

    folder_index = os.path.join(web_root, "index.html")
    with open(folder_index, "w", encoding="utf-8") as f:
        f.write(base_html.replace("__DATA_JSON__", json.dumps({"order": order, "decks": decks_folder, "downloadable": True}, ensure_ascii=False)))

    with open(os.path.join(web_root, ".nojekyll"), "w", encoding="utf-8") as f:
        f.write("")

    os.makedirs(os.path.dirname(os.path.abspath(single_html)), exist_ok=True)
    with open(single_html, "w", encoding="utf-8") as f:
        f.write(base_html.replace("__DATA_JSON__", json.dumps({"order": order, "decks": decks_single, "downloadable": False}, ensure_ascii=False)))

    sz_mb = os.path.getsize(single_html) / (1024 * 1024)
    print(f"[OK] {single_html} ({sz_mb:.2f} MB single-file) + {folder_index}: {len(deck_entries)} decks, {total_slides} SVG slides, {total_links} interactive links.")


if __name__ == "__main__":
    main()
