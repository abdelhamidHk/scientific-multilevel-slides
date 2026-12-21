#!/usr/bin/env python3
"""End-to-end check of the skill: scaffold, build, check, and the guards that must fire.

Usage: python3 tests/smoke_test.py [work_dir]   (default: a fresh temporary directory)
Exit 0 when every step behaves; prints each step as PASS / FAIL.
"""
import json
import os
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
    step("make all (build, bundle, check, web)", *run("make all", proj))
    for f in ("pdf/main.pdf", "web/index.html", "web/presentations.html", "AGENTS.md", "CLAUDE.md",
              "tracking/04_storyboard.md"):
        step(f"exists {f}", os.path.exists(os.path.join(proj, f)))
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
    open(coupling, "w").write(src.replace("\\linkBox{derivation}{s2_derivation}{BLK}", ""))
    ok, out = run("make -s check-links", proj, expect_ok=False)
    step("check-links reports an unreachable deck", ok and "UNREACHABLE" in out, out)
    open(coupling, "w").write(src)

    ok, out = run([sys.executable, INIT, "--out", proj, "--upgrade"], work)
    step("upgrade keeps slides", ok and open(coupling).read() == src, out)

    print(f"\n{'ALL PASS' if not failures else str(len(failures)) + ' FAILED'}  ({proj})")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
