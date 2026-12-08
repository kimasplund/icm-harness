#!/usr/bin/env python3
"""Claude Code PreToolUse hook: refuse writes into a stage's output/ until the previous stage passed.

Wired in .claude/settings.json for Write|Edit|MultiEdit|NotebookEdit. Reads the hook JSON on stdin.
If the target file sits under <stage>/output/ and the stage before it (same parent folder, next
lower number) has no output/check.md whose first non-empty line starts with "pass", exit 2 with
the reason on stderr: Claude Code blocks the call and shows Claude why.

Branches: when the previous number has variants (03a_, 03b_), one passed variant is enough.
The first stage of a sequence is never gated. Anything outside a stage output/ passes untouched.
Bypass for one session: start Claude Code with ICM_GATE=off in its environment.

Scope: covers the file-editing tools only. Shell redirection (echo > file) is not seen here; this
is a guardrail against an agent running ahead, not a security boundary. Standard library only.
"""
import json
import os
import re
import sys
from pathlib import Path

STAGE = re.compile(r"^(\d{2})([a-z]?)_")


def first_line(p):
    try:
        for l in p.read_text(encoding="utf-8", errors="replace").splitlines():
            if l.strip():
                return l.strip()
    except OSError:
        pass
    return ""


def main():
    if os.environ.get("ICM_GATE", "").lower() == "off":
        return 0
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0  # not our business to break the session on malformed input
    ti = data.get("tool_input") or {}
    target = ti.get("file_path") or ti.get("notebook_path")
    if not target:
        return 0
    base = Path(data.get("cwd") or os.getcwd())
    path = (base / target).resolve() if not os.path.isabs(target) else Path(target).resolve()

    # Find the nearest ancestor that is a stage folder with output/ directly below it.
    parts = path.parts
    stage = None
    for i in range(len(parts) - 2, 0, -1):
        if parts[i + 1] == "output" and STAGE.match(parts[i]):
            stage = Path(*parts[: i + 1])
            break
    if stage is None:
        return 0

    num = int(STAGE.match(stage.name).group(1))
    try:
        siblings = [p for p in stage.parent.iterdir() if p.is_dir() and STAGE.match(p.name)]
    except OSError:
        return 0
    lower = sorted({int(STAGE.match(p.name).group(1)) for p in siblings
                    if int(STAGE.match(p.name).group(1)) < num})
    if not lower:
        return 0  # first stage of its sequence
    prev_num = lower[-1]
    prevs = sorted(p for p in siblings if int(STAGE.match(p.name).group(1)) == prev_num)

    verdicts = {p.name: first_line(p / "output" / "check.md") for p in prevs}
    if any(v.lower().startswith("pass") for v in verdicts.values()):
        return 0

    names = ", ".join(verdicts)
    detail = "; ".join(f"{k}: {v or 'no output/check.md'}" for k, v in verdicts.items())
    sys.stderr.write(
        f"ICM gate: {stage.name} cannot be written yet. The previous stage ({names}) has not passed "
        f"its check ({detail}).\n"
        f"Stop here. Run that stage's ## Check. Script or small-model check: write its verdict to "
        f"<stage>/output/check.md (first line 'pass' or 'fail: <why>'). Human check: show the person "
        f"what to review and wait; record their verdict as 'pass: approved by <name>' only after "
        f"they give it.\n"
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
