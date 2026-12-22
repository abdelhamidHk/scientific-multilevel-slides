#!/usr/bin/env python3
"""End-to-end check of the skill: scaffold, build, check, and the guards that must fire.

Usage: python3 tests/smoke_test.py [work_dir]   (default: a fresh temporary directory)
Exit 0 when every step behaves; prints each step as PASS / FAIL.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

SKILL = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
INIT = os.path.join(SKILL, "scripts", "init_presentation.py")
failures = []


def run(cmd, cwd, expect_ok=True):
    res = subprocess.run(cmd, cwd=cwd, shell=isinstance(cmd, str), capture_output=True, text=True)
    return (res.returncode == 0) == expect_ok, res.stdout + res.stderr


def step(name, ok, out=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}")
    if not ok:
        failures.append(name)
        print("      " + "\n      ".join(out.strip().splitlines()[-12:]))


def main():
    work = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(prefix="sms_smoke_")
    proj = os.path.join(work, "talk")
    shutil.rmtree(proj, ignore_errors=True)

    step("scaffold", *run([sys.executable, INIT, "--out", proj, "--title", "Smoke", "--author", "Test"], work))
    step("make all (build, bundle, check, web)", *run("make -j4 all", proj))
    for f in ("pdf/main.pdf", "web/index.html", "web/presentations.html", "AGENTS.md", "CLAUDE.md",
              "tracking/04_storyboard.md"):
        step(f"exists {f}", os.path.exists(os.path.join(proj, f)))
    page = open(os.path.join(proj, "web", "index.html"), encoding="utf-8").read()
    data = json.loads(re.search(r"const DATA = (\{.*\});", page).group(1).replace("<\\/", "</"))
    names = []

    def walk(nodes):
        for n in nodes:
            names.append(n["text"])
            walk(n["kids"])
    walk(data["tree"])
    step("contents page lists every slide, as a tree", len(names) == 5 and data["tree"][1]["kids"][0]["kids"], str(names))
    step("viewer: no placeholder left, titles escaped", not re.search(r"__[A-Z_]+__", page) and "Equations &amp; Jump" in page)
    sys.path.insert(0, os.path.join(proj, "scripts"))
    from build_web import title_html
    got = title_html(r"R\&D: $\alpha_f$, $\mathbf{u}^{n+1}$ -- \mbox{A-B} <é>")
    step("slide titles become HTML", got == "R&amp;D: α<sub>f</sub>, <b>u</b><sup>n+1</sup> – A-B &lt;é&gt;", got)

    slides_tex = os.path.join(proj, "01_coupling", "content.tex")
    ok, out = run("make -s fill SLIDE=s1_coupling && make -s standalone && python3 scripts/fill_width.py --report coupling", proj)
    m = re.search(r"coupling/s1_coupling\s+([\d.]+)\s+([\d.]+)", out)
    step("fill_width gives equal side margins", ok and m and all(0.4 <= float(x) <= 0.8 for x in m.groups())
         and "zoom=" in open(slides_tex).read(), out)
    ok, out = run("make -s fill SLIDE=no_such_slide", proj, expect_ok=False)
    step("fill_width refuses an unknown slide", ok and "no such slide" in out, out)
    ok, out = run([sys.executable, INIT, "--out", proj], work, expect_ok=False)
    step("init refuses a non-empty directory", ok, out)

    content = os.path.join(proj, "01_formulation", "content.tex")
    backup = open(content).read()
    with open(content, "a") as f:
        f.write("\\begin{frame}[label=s0_equations]{Bad}\n\\begin{tikzpicture}\\begin{scope}[scale=2]"
                "\\node (B) {Level 1};\\linkBox{derivation}{s2_derivation}{B}\\end{scope}\\end{tikzpicture}\n\\end{frame}\n")
    ok, out = run("make -s standalone && python3 scripts/lint_deck.py", proj, expect_ok=False)
    step("lint fails on duplicate label, scaled \\linkBox, 'Level N'",
         ok and "used in several decks" in out and "scaled scope" in out and "Level N" in out, out)
    open(content, "w").write(backup)

    m = json.load(open(os.path.join(proj, "decks.json")))
    m["decks"][1]["title"] = "Renamed"
    json.dump(m, open(os.path.join(proj, "decks.json"), "w"), indent=2)
    ok, out = run("make -s sync", proj)
    wrapper = open(os.path.join(proj, "01_formulation", "01_formulation.tex")).read()
    step("sync propagates a title change", ok and "\\title{Renamed}" in wrapper, out)

    coupling = os.path.join(proj, "01_coupling", "content.tex")
    src = open(coupling).read()
    open(coupling, "w").write(src.replace("\\linkBox{derivation}{s2_derivation}{SCH}", ""))
    ok, out = run("make -s check-links", proj, expect_ok=False)
    step("check-links reports an unreachable deck", ok and "UNREACHABLE" in out, out)
    open(coupling, "w").write(src)

    ok, out = run([sys.executable, INIT, "--out", proj, "--upgrade"], work)
    step("upgrade keeps slides", ok and open(coupling).read() == src, out)

    print(f"\n{'ALL PASS' if not failures else str(len(failures)) + ' FAILED'}  ({proj})")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
