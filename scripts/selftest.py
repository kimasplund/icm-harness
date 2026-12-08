#!/usr/bin/env python3
"""Self-test for icm-harness: builds a throwaway two-stage workspace, wires it, exercises
status, budget, gate and (if given) icm-architect's links.py. Deletes the workspace afterwards.

    python3 -I selftest.py [--links PATH_TO_icm-architect/scripts/links.py] [--keep]

Prints one line per test and exits 1 if any failed. Standard library only.
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PY = sys.executable

FILES = {
    "AGENTS.md": "# Selftest - entry catalog\n\nTwo-stage test pipeline.\n\n| If | Go to |\n|---|---|\n"
                 "| new run | [01_research](01_research/CONTEXT.md) |\n| status | scan `0*/output/` |\n",
    "CONTEXT.md": "# Selftest - pipeline map\n\n01_research -> 02_draft. Factory: [voice](_shared/voice.md).\n",
    "_shared/voice.md": "# Voice - rules\n\nShort sentences.\n",
    "01_research/CONTEXT.md": "# 01_research - gather notes\n\nOne job: gather notes.\n\n## Inputs\n"
                              "- Reference (every run): `../_shared/voice.md`\n\nDo NOT load: `02_draft/`.\n\n"
                              "## Process\n1. Write notes.\n\n## Outputs\n- `notes.md` -> `output/`\n\n"
                              "## Check\nA person reads notes.md.\n",
    "01_research/output/.gitkeep": "",
    "02_draft/CONTEXT.md": "# 02_draft - write draft\n\nOne job: draft.\n\n## Inputs\n"
                           "- Working (this run): `../01_research/output/notes.md`\n"
                           "- Reference (every run): `../_shared/voice.md`\n\n## Process\n1. Draft.\n\n"
                           "## Outputs\n- `draft.md` -> `output/`\n\n## Check\n"
                           "Script: `python -I _tools/icm_budget.py` exits 0.\n",
    "02_draft/output/.gitkeep": "",
}


def run(args, stdin=None, cwd=None):
    p = subprocess.run(args, input=stdin, capture_output=True, text=True, cwd=cwd)
    return p.returncode, p.stdout + p.stderr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--links")
    ap.add_argument("--keep", action="store_true")
    a = ap.parse_args()
    tmp = Path(tempfile.mkdtemp(prefix="icm-selftest-"))
    ws = tmp / "ws"
    for rel, body in FILES.items():
        f = ws / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(body, encoding="utf-8")

    results = []

    def check(name, ok, detail=""):
        results.append(ok)
        print(f"{'PASS' if ok else 'FAIL'}  {name}" + ("" if ok else f"\n      {detail.strip()[:600]}"))

    def gate(target):
        payload = json.dumps({"hook_event_name": "PreToolUse", "tool_name": "Write", "cwd": str(ws),
                              "tool_input": {"file_path": str(ws / target), "content": "x"}})
        return run([PY, "-I", str(ws / "_tools/icm_gate.py")], stdin=payload)

    code, out = run([PY, "-I", str(HERE / "wire.py"), str(ws)])
    check("wire.py wires a fresh workspace", code == 0 and "added    _tools/icm_gate.py" in out, out)
    code, out = run([PY, "-I", str(HERE / "wire.py"), str(ws)])
    check("wire.py is idempotent", code == 0 and "added" not in out and "appended" not in out, out)
    try:
        s = json.loads((ws / ".claude/settings.json").read_text())
        ok = len(s["hooks"]["PreToolUse"]) == 1 and "Edit(**/_shared/**)" in s["permissions"]["ask"]
    except Exception as e:  # noqa: BLE001
        ok, s = False, e
    check("settings.json valid, hooks not duplicated", ok, str(s))
    check("CLAUDE.md is the @AGENTS.md pointer", (ws / "CLAUDE.md").read_text().strip() == "@AGENTS.md")
    check("skills, agent, rule installed", all((ws / ".claude" / p).is_file() for p in (
        "skills/icm-run/SKILL.md", "skills/icm-check/SKILL.md", "skills/icm-status/SKILL.md",
        "agents/icm-checker.md", "rules/icm-stages.md")))

    code, out = run([PY, "-I", str(ws / "_tools/icm_status.py")])
    check("status: fresh pipeline -> next: run 01_research", code == 0 and "next: run 01_research" in out, out)

    code, out = gate("01_research/output/notes.md")
    check("gate: first stage is open", code == 0, out)
    code, out = gate("02_draft/output/draft.md")
    check("gate: stage 02 blocked while 01 has no verdict (exit 2)", code == 2 and "ICM gate" in out, out)
    code, out = gate("02_draft/CONTEXT.md")
    check("gate: files outside output/ untouched", code == 0, out)
    code, out = gate("_shared/voice.md")
    check("gate: non-stage files untouched", code == 0, out)

    (ws / "01_research/output/notes.md").write_text("---\nstatus: draft\n---\n# Notes\n")
    code, out = run([PY, "-I", str(ws / "_tools/icm_status.py")])
    check("status: output without verdict -> awaiting check", "awaiting check" in out, out)

    (ws / "01_research/output/check.md").write_text("fail: missing sources\nchecked-by: person\n")
    code, out = gate("02_draft/output/draft.md")
    check("gate: blocked after fail verdict", code == 2 and "fail: missing sources" in out, out)
    code, out = run([PY, "-I", str(ws / "_tools/icm_status.py")])
    check("status: FAIL reported, exit 1", code == 1 and "FAIL: missing sources" in out, out)
    code, out = run([PY, "-I", str(ws / "_tools/icm_status.py"), "--brief"])
    check("status --brief exits 0 even on FAIL (hook-safe)", code == 0 and out.startswith("ICM ./"), out)

    (ws / "01_research/output/check.md").write_text("pass: approved by person 2026-01-01\nchecked-by: person\n")
    code, out = gate("02_draft/output/draft.md")
    check("gate: open after pass verdict", code == 0, out)

    # branches: 03a / 03b after 02
    for b in ("03a_short", "03b_long"):
        (ws / b / "output").mkdir(parents=True)
        (ws / b / "CONTEXT.md").write_text(f"# {b} - variant\n\n## Inputs\n- Working (this run): `../02_draft/output/draft.md`\n")
    (ws / "04_publish/output").mkdir(parents=True)
    (ws / "02_draft/output/draft.md").write_text("# Draft\n")
    (ws / "02_draft/output/check.md").write_text("pass\nchecked-by: script\n")
    (ws / "03b_long/output/long.md").write_text("# Long\n")
    (ws / "03b_long/output/check.md").write_text("pass\n")
    code, out = gate("04_publish/output/final.md")
    check("gate: one passed branch (03b) opens stage 04", code == 0, out)
    code, out = run([PY, "-I", str(ws / "_tools/icm_status.py")])
    check("status: untaken branch 03a not reported as next", "skipped (branch not taken)" in out and "next: run 04_publish" in out, out)

    code, out = run([PY, "-I", str(ws / "_tools/icm_budget.py"), str(ws / "02_draft")])
    check("budget: measures stage 02 within 8000", code == 0 and "ok, budget 8000" in out and "notes.md" in out, out)
    code, out = run([PY, "-I", str(ws / "_tools/icm_budget.py"), str(ws / "02_draft"), "--max", "10"])
    check("budget: flags over-budget stage, exit 1", code == 1 and "OVER" in out, out)

    if a.links:
        shutil.copy2(a.links, ws / "_tools/links.py")
        code, out = run([PY, "-I", str(ws / "_tools/links.py")])
        check("icm-architect links.py passes on the wired workspace", code == 0, out)

    if a.keep:
        print(f"kept: {ws}")
    else:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"\n{sum(results)}/{len(results)} passed")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
