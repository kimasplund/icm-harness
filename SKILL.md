---
name: icm-harness
description: Wire an existing ICM workspace (AGENTS.md plus numbered stage folders with CONTEXT.md contracts) for Claude Code - a hook that keeps the next stage closed until the last check passes, status on session start, /icm-run, /icm-check and /icm-status, an icm-checker subagent, and context-budget and status tools. Use right after icm-architect builds or restructures a workspace in Claude Code, or for "wire this ICM", "add the gates", "enforce the checks".
license: MIT
---

# ICM for Claude Code

icm-architect designs the workspace; this skill makes Claude Code enforce it. The workspace stays vendor-neutral: everything added lives in `.claude/` (ignored by other agents), in `_tools/icm_*.py` (standard-library Python), plus a one-line `CLAUDE.md` pointer and one short section in the root `CONTEXT.md`.

What each piece enforces:

| Piece | Invariant it backs |
|---|---|
| `_tools/icm_gate.py` as a PreToolUse hook: blocks Write/Edit into `NN_*/output/` until the previous stage's `output/check.md` starts with `pass` | 6, every step ends at a check |
| `/icm-run NN`: runs one stage in a forked subagent that starts with no conversation history and reads only the contract's inputs | 7, load only what the step needs |
| `/icm-check NN [pass \| fail: why]`: runs the stage's script or small-model check, or records a person's verdict | 6 |
| `icm-checker` subagent (haiku, read-only tools) | 6, the "small model" check |
| `_tools/icm_status.py`, also run by a SessionStart hook | 9, status lives on disk |
| `_tools/icm_budget.py` | 7, the ~8,000-token ceiling |
| `ask` permission rules on `_shared/`, `_templates/`, `check.md` | 5, factory vs product; 6, nobody writes a person's verdict silently |
| `.claude/rules/icm-stages.md`, loaded when Claude touches a stage folder | 1 and 4 |

## Steps

1. **Confirm it is an ICM workspace.** Root `AGENTS.md` and at least one `NN_name/CONTEXT.md`. If not, use icm-architect first (Build or Restructure), and come back.
2. **Ask before adding files.** Tell the person what will be added (the table above) and that nothing existing is overwritten. One extension of the method comes with it: every check, a person's included, leaves `output/check.md`, so the gate can read it. Proceed on their yes.
3. **Dry run**: `python3 -I <this skill>/scripts/wire.py <workspace> --dry-run`. Show the list. Anything marked SKIPPED or WARN needs the person's decision (`--force` replaces differing copies of this skill's own files only). On Windows use `py -3` for `python3` and pass `--python "py -3"`.
4. **Wire**: the same command without `--dry-run`.
5. **Validate**:
   - `python3 -I _tools/icm_status.py` lists every stage.
   - `python3 -I _tools/icm_budget.py` shows each stage's load; anything OVER gets split or its Inputs tightened (icm-architect, references/core.md).
   - If the workspace has icm-architect's `_tools/links.py`, run `python3 -I _tools/links.py`.
   - Then the walk test from icm-architect.
6. **Hand over**: the person starts a new Claude Code session from the workspace root (hooks, skills and rules load at session start; the folder holding `.claude/` must be the project root). Day-to-day loop: `/icm-run 01` -> review -> `/icm-check 01` (or `/icm-check 01 pass`) -> `/icm-run 02` -> ...

## Limits to state plainly

- The gate sees Claude Code's file-editing tools only. A shell redirect (`echo > 02_x/output/f`) is not seen: it is a guardrail against running ahead, not a security boundary.
- `ICM_GATE=off` in Claude Code's environment disables the gate for that session.
- Stages are found by folder name (`NN_` or `NNx_`, depth up to 4, outside dot-folders, `_archive/`, `_templates/`). A sequence is the set of stage folders sharing a parent.
- Token counts are characters / 4: good for catching a stage 3x over budget, not for billing.

## Self-test

`python3 -I <this skill>/scripts/selftest.py [--links <icm-architect>/scripts/links.py]` builds a throwaway workspace, wires it and checks the gate, status and budget behaviour. Expect every line PASS.
