# icm-harness

Makes Claude Code enforce an ICM workspace. Unofficial companion to [RinDig/icm-architect](https://github.com/RinDig/icm-architect) (MIT), which designs the workspace.

ICM (Interpretable Context Methodology) replaces agent orchestration code with a folder structure: numbered stage folders, a `CONTEXT.md` contract per stage, and a check at the end of every stage. icm-architect builds that structure and stays vendor-neutral. icm-harness binds it to Claude Code's runtime:

| Piece | What it does |
|---|---|
| `icm_gate.py` (PreToolUse hook) | blocks writes into stage N+1's `output/` until stage N's `output/check.md` starts with `pass` |
| `/icm-run NN` | runs one stage in a forked subagent that loads only the inputs the contract lists |
| `/icm-check NN [pass \| fail: why]` | runs the stage's script check, sends it to the `icm-checker` subagent (Haiku, read-only), or records your verdict |
| `/icm-status`, `icm_status.py` | status read from disk; also printed at session start |
| `icm_budget.py` | estimates each stage's context load against the ~8,000-token ceiling |
| `ask` permission rules | Claude must ask before touching `_shared/`, `_templates/` or any `check.md` |

## Install

Give [SETUP.md](SETUP.md) to Claude Code with *"Follow this setup spec."* It installs icm-architect at a pinned commit, has Claude review that code, installs this repo as `~/.claude/skills/icm-harness`, and runs the self-test.

## Use

1. *"ICM this: <the recurring work>"*: icm-architect interviews you and scaffolds the workspace.
2. *"Wire this ICM for Claude Code."*: icm-harness shows a dry run, asks, then wires it.
3. Restart Claude Code from the workspace root, then loop: `/icm-run 01` → review → `/icm-check 01` → `/icm-run 02` …

More in [docs/usage.md](docs/usage.md).

## Layout

```
icm-harness/                 repo root = skill folder
├── SKILL.md                 name: icm-harness
├── SETUP.md                 install spec for Claude Code
├── scripts/                 wire.py, selftest.py, icm_status.py, icm_budget.py, icm_gate.py
├── assets/claude/           copied into each wired workspace's .claude/
│   ├── settings.json        hooks + ask rules
│   ├── skills/              icm-run, icm-check, icm-status
│   ├── agents/icm-checker.md
│   └── rules/icm-stages.md
└── docs/
    ├── usage.md             day-to-day use, what enforces what
    ├── method.md            the ICM method, corrected and organised
    ├── changes-from-pdf.md  corrections to the source PDF, sources
    ├── chat-notes.md        design notes: ICM vs agent frameworks, naming
    └── source/              original PDF and the original single-file setup spec
```

## Test

```
python3 -I scripts/selftest.py [--links ~/.claude/skills/icm-architect/scripts/links.py]
```

## Limits

- The gate sees Claude Code's file-editing tools only; shell redirects get past it. It stops Claude from running ahead; it is not a security boundary.
- `ICM_GATE=off` in Claude Code's environment disables the gate for that session.
- Claude Code must be started from the workspace root, or the hooks and session-start status won't load.
- Token counts are characters ÷ 4: good enough to spot a stage 3× over budget, not for billing.

## License

MIT. See [LICENSE](LICENSE).
