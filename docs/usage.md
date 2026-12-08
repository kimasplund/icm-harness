# Using icm-harness

## Start

- New workflow: open Claude Code in an empty folder and say *"ICM this: <describe the recurring work>"*. icm-architect interviews, picks the form, scaffolds, runs the walk test.
- Existing mess: *"Restructure this folder into an ICM workspace."* Nothing moves before you approve the migration table.
- Then: *"Wire this ICM for Claude Code."* (icm-harness: shows a dry run, asks, wires.) Restart Claude Code from the workspace root.
- Run: `/icm-run 01 [notes]` → review the output → `/icm-check 01` (script or model check) or `/icm-check 01 pass` / `/icm-check 01 fail: <why>` (your verdict) → `/icm-run 02` …

## What enforces what (in a wired workspace)

| You do | What happens |
|---|---|
| Start or resume a session | SessionStart hook prints one status line per sequence into Claude's context |
| `/icm-run NN` | a forked subagent with no conversation history reads `AGENTS.md`, the stage contract and its listed inputs only, writes outputs, stops before the check |
| Claude tries to write stage N+1 output early | `icm_gate.py` blocks it (exit 2) and tells Claude which verdict is missing |
| `/icm-check NN` | runs the contract's script, or sends criteria + output paths to `icm-checker` (haiku, read-only), or lists what you should review |
| Any write to `_shared/`, `_templates/` or a `check.md` | Claude Code asks you first |
| `/icm-status` | status from disk; add "and the budget" for per-stage token load |

Limits: the gate watches Claude Code's file-edit tools, not shell redirects; `ICM_GATE=off` in Claude Code's environment disables it for that session; for unattended script/model-checked runs, remove the `Edit(**/output/check.md)` ask rule from `.claude/settings.json`.

## Updating

`git -C ~/.claude/skills/icm-architect fetch && git -C ~/.claude/skills/icm-architect log --oneline HEAD..origin/main` → read the changes → check out the new commit → repeat steps 3 and 5 of [SETUP.md](../SETUP.md). Update icm-harness itself with `git -C ~/.claude/skills/icm-harness pull`, then re-run its self-test.
