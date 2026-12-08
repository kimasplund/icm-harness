#!/usr/bin/env python3
"""Wire an ICM workspace for Claude Code. Adds files; never overwrites or deletes.

    python3 -I wire.py WORKSPACE [--dry-run] [--force] [--python CMD]

Does, in WORKSPACE:
  _tools/icm_status.py, icm_budget.py, icm_gate.py   copied (existing different file: skipped)
  .claude/skills/icm-run|icm-check|icm-status/      copied (same rule)
  .claude/agents/icm-checker.md, .claude/rules/icm-stages.md
  .claude/settings.json                              merged: ask rules unioned, hook groups added
                                                     only if no hook already calls icm_*.py
  CLAUDE.md                                          created as "@AGENTS.md" only if no CLAUDE.md
                                                     or .claude/CLAUDE.md exists
  CONTEXT.md                                         "## Gate records" section appended once

--force replaces differing copies of the files above (never settings.json, CLAUDE.md, CONTEXT.md).
--python CMD writes CMD instead of python3 into hook commands (e.g. "py -3" on Windows).
Exit 1 on a precondition failure. Standard library only.
"""
import argparse
import filecmp
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent  # the icm-harness skill folder
GATE_SECTION = """
## Gate records

Every check, a person's included, leaves `output/check.md` in its stage: line 1 is `pass` or `fail: <why>`, line 2 says who checked (`checked-by: person | script | <model>`). A person's approval reads `pass: approved by <name> <date>`. Status is read from these files, and the next stage stays closed until the previous one's file starts with `pass`. (This makes invariant 6 record human checks too, so tools can read every gate from disk.)
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workspace")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--python", default="python3")
    a = ap.parse_args()
    ws = Path(a.workspace).expanduser().resolve()
    log = []

    if not (ws / "AGENTS.md").is_file():
        print(f"STOP: {ws}/AGENTS.md not found. This is not an ICM workspace yet: build or "
              f"restructure it with icm-architect first.")
        return 1
    stages = [p for p in ws.rglob("CONTEXT.md") if p.parent != ws and p.parent.name[:2].isdigit()]
    if not stages:
        log.append("warn: no numbered stage folder with a CONTEXT.md found; gates will have nothing to guard")

    def put(src, dst):
        rel = dst.relative_to(ws).as_posix()
        if dst.exists():
            if filecmp.cmp(src, dst, shallow=False):
                log.append(f"same     {rel}")
                return
            if not a.force:
                log.append(f"SKIPPED  {rel} (exists and differs; rerun with --force to replace)")
                return
            log.append(f"replaced {rel}")
        else:
            log.append(f"added    {rel}")
        if not a.dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)

    for s in sorted((HERE / "scripts").glob("icm_*.py")):
        put(s, ws / "_tools" / s.name)
    claude_src = HERE / "assets" / "claude"
    for s in sorted(claude_src.rglob("*")):
        if s.is_file() and s.name != "settings.json":
            put(s, ws / ".claude" / s.relative_to(claude_src))

    # settings.json merge
    ours = json.loads((claude_src / "settings.json").read_text(encoding="utf-8"))
    if a.python != "python3":
        for groups in ours["hooks"].values():
            for g in groups:
                for h in g["hooks"]:
                    h["command"] = h["command"].replace("python3", a.python, 1)
    sp = ws / ".claude" / "settings.json"
    if sp.exists():
        try:
            cur = json.loads(sp.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            print(f"STOP: {sp} is not valid JSON ({e}). Fix it, then rerun.")
            return 1
    else:
        cur = {}
    perms = cur.setdefault("permissions", {})
    ask = perms.setdefault("ask", [])
    for r in ours["permissions"]["ask"]:
        if r not in ask:
            ask.append(r)
            log.append(f"settings ask rule {r}")
    hooks = cur.setdefault("hooks", {})
    existing = json.dumps(hooks)
    for event, groups in ours["hooks"].items():
        for g in groups:
            script = "icm_gate.py" if event == "PreToolUse" else "icm_status.py"
            if script in existing:
                log.append(f"settings {event} hook already calls {script}: left as is")
                continue
            hooks.setdefault(event, []).append(g)
            log.append(f"settings {event} hook -> {script}")
    if not a.dry_run:
        sp.parent.mkdir(parents=True, exist_ok=True)
        sp.write_text(json.dumps(cur, indent=2) + "\n", encoding="utf-8")

    # CLAUDE.md pointer
    cm = [p for p in (ws / "CLAUDE.md", ws / ".claude" / "CLAUDE.md") if p.exists()]
    if not cm:
        log.append("added    CLAUDE.md (@AGENTS.md)")
        if not a.dry_run:
            (ws / "CLAUDE.md").write_text("@AGENTS.md\n", encoding="utf-8")
    elif not any(l.strip() == "@AGENTS.md" for p in cm for l in p.read_text(encoding="utf-8").splitlines()):
        log.append(f"WARN     {cm[0].relative_to(ws)} has no '@AGENTS.md' line: Claude Code may not load "
                   f"AGENTS.md. Move its content into AGENTS.md or a shelf, then make it the one-line pointer.")

    # Gate records section
    ctx = ws / "CONTEXT.md"
    if not ctx.is_file():
        log.append("WARN     root CONTEXT.md missing: add one (icm-architect writes it) and rerun for the gate note")
    elif "## Gate records" not in ctx.read_text(encoding="utf-8"):
        log.append("appended CONTEXT.md ## Gate records")
        if not a.dry_run:
            with ctx.open("a", encoding="utf-8") as f:
                f.write(GATE_SECTION)

    print(("DRY RUN, nothing written\n" if a.dry_run else "") + "\n".join(log))
    print("\nNext: start a new Claude Code session from this folder so the hooks, skills and rules load.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
