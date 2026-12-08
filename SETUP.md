# icm-harness: setup spec

> **Claude Code:** this file is an install job. Do the steps in order, stop where it says stop, and finish with the report in step 6. Reference material is in `docs/`; read it only if a step points there or the person asks.

What this sets up, at user level so every project can use it:

```
~/.claude/skills/
├── icm-architect/   upstream skill (RinDig/icm-architect, MIT), pinned commit, unmodified
│                    designs ICM workspaces (Build) or migrates messy folders into one (Restructure)
└── icm-harness/     this repo (MIT): wires a finished ICM workspace so Claude Code enforces it
    ├── SKILL.md
    ├── scripts/     wire.py, selftest.py, icm_status.py, icm_budget.py, icm_gate.py
    └── assets/claude/   per-workspace .claude/: settings.json (hooks + ask rules),
                         skills icm-run / icm-check / icm-status, agent icm-checker, rule icm-stages
```

Why two skills: icm-architect is the maintained source of the method and stays vendor-neutral and untouched, so it can be updated with `git pull`. Everything Claude Code-specific lives in icm-harness, which only adds files to a workspace (`.claude/`, `_tools/icm_*.py`, a `CLAUDE.md` pointer, one section in the root `CONTEXT.md`).

---

## 1. Preflight

Run and report each result; stop on a hard failure.

| Check | Command | Need |
|---|---|---|
| git | `git --version` | any (hard) |
| Python | `python3 --version` (Windows: `py -3 --version`) | 3.8+ (hard) |
| Claude Code | `claude --version` | any; 2.1.277+ also reads `AGENTS.md` natively, older versions rely on the `@AGENTS.md` pointer this setup writes |
| Existing installs | `ls -la ~/.claude/skills/icm-architect ~/.claude/skills/icm-harness` | see steps 2 and 4 |

On Windows, substitute `py -3` for `python3` everywhere below.

## 2. Install icm-architect (upstream, pinned)

Pinned commit: `8bc2f5610d3843b3ffa31a142effe6b6337fef3c` (main as of 2026-12-08).

- **Not installed:**
  ```
  git clone https://github.com/RinDig/icm-architect.git ~/.claude/skills/icm-architect
  git -C ~/.claude/skills/icm-architect checkout --detach 8bc2f5610d3843b3ffa31a142effe6b6337fef3c
  ```
- **Installed and it is a clone of that repo** (`git -C ~/.claude/skills/icm-architect remote get-url origin`): show the person `git -C ~/.claude/skills/icm-architect status --short` and the current HEAD. If clean, `fetch` and check out the pinned commit. If it has local changes, stop and ask.
- **Installed but not a clone, or a different repo:** stop and ask (rename the old folder, or skip this step).
- **No network to GitHub:** stop and tell the person to download the repo zip at that commit and unzip it to `~/.claude/skills/icm-architect/` (the folder name must be exactly `icm-architect`, with `SKILL.md` directly inside).

Verify:
```
git -C ~/.claude/skills/icm-architect rev-parse HEAD        # must print 8bc2f5610d3843b3ffa31a142effe6b6337fef3c
sha256sum ~/.claude/skills/icm-architect/SKILL.md           # f655cd999ab3181ed04e00ad5eaa2733b69481765d5231b6cfe79a9b6222e96a
ls ~/.claude/skills/icm-architect/references ~/.claude/skills/icm-architect/scripts ~/.claude/skills/icm-architect/assets/templates
```
Expected: `references/` has core.md, forms.md, system-map.md, bundle-from-sources.md; `scripts/` has index.py, links.py, quotes.py, viz.py; `assets/templates/` has 14 files including entry.md and stage-CONTEXT.md. (On macOS use `shasum -a 256`.)

## 3. Review the third-party code (do not skip)

It is code from the internet that will run on this machine. Read `SKILL.md` and run:
```
grep -nE "import (socket|subprocess|requests|http)|urllib\.request|os\.system|os\.popen|eval\(|exec\(|rmtree|unlink\(|os\.remove" ~/.claude/skills/icm-architect/scripts/*.py
```
At the pinned commit this prints nothing: the four scripts are standard-library only, make no network calls and delete nothing; they write only `_index.md`, a `--graph` file and `viz.html`. One thing to know: `viz.html` loads cytoscape and marked from cdn.jsdelivr.net when opened in a browser. If the grep prints anything, or the SHA in step 2 differs, stop and show the person.

## 4. Install icm-harness

The repo root is the skill folder, so the install is a clone (or a link to a local checkout). The folder must be named exactly `icm-harness` to match `name:` in `SKILL.md`.

If `~/.claude/skills/icm-harness/` already exists, stop and ask (rename it to `icm-harness.bak-<date>` with their yes, then continue). If an older `~/.claude/skills/icm-claude-code/` exists (the pre-rename version), tell the person and ask whether to remove it, since both would wire the same files.

- **From GitHub** (once published; replace `<owner>`):
  ```
  git clone https://github.com/<owner>/icm-harness.git ~/.claude/skills/icm-harness
  ```
- **From a local checkout** (development; edits to the checkout take effect immediately):
  ```
  ln -s /path/to/icm-harness ~/.claude/skills/icm-harness
  ```

## 5. Self-test

```
python3 -I ~/.claude/skills/icm-harness/scripts/selftest.py --links ~/.claude/skills/icm-architect/scripts/links.py
```
Expected: `20/20 passed` (19 without `--links`). It builds a throwaway two-stage workspace in the temp folder, wires it, checks that the gate blocks stage 02 until stage 01's `check.md` says `pass`, that branches (`03a_`/`03b_`) work, that status and budget report correctly, and that icm-architect's link checker accepts the wired workspace. It deletes the workspace afterwards. Any FAIL: stop and show the output.

Then confirm Claude Code sees both skills: start a new session (skills added mid-session may not be listed until then) and check that `icm-architect` and `icm-harness` both appear when you type `/` (or ask Claude Code which skills it has).

## 6. Report to the person

Keep it to this:
- icm-architect: installed at `<sha>`; code review result (step 3).
- icm-harness: installed from `<clone url | local path>` at `<sha>`; self-test X/X.
- Anything skipped or needing their decision.
- How to start: the four lines under "Start" in [docs/usage.md](docs/usage.md).

Stop here. Do not build a workspace unless asked.
