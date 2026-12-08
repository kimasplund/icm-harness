# ICM Architect for Claude Code: setup spec

> **Claude Code:** this file is an install job. Do Part 1 in order, stop where it says stop, and finish with the report in 1.6. Parts 2–4 are reference: read them only if a step points there or the person asks. The files to install are embedded at the end, each with a SHA-256; install them with the extractor in 1.4, never by retyping.

What this sets up, at user level so every project can use it:

```
~/.claude/skills/
├── icm-architect/        upstream skill (RinDig/icm-architect, MIT), pinned commit, unmodified
│                         designs ICM workspaces (Build) or migrates messy folders into one (Restructure)
└── icm-claude-code/      companion skill (embedded below, MIT)
    ├── SKILL.md          wires a finished ICM workspace so Claude Code enforces it
    ├── scripts/          wire.py, selftest.py, icm_status.py, icm_budget.py, icm_gate.py
    └── assets/claude/    per-workspace .claude/: settings.json (hooks + ask rules),
                          skills icm-run / icm-check / icm-status, agent icm-checker, rule icm-stages
```

Why two skills: icm-architect is the maintained source of the method and stays vendor-neutral and untouched, so it can be updated with `git pull`. Everything Claude Code-specific lives in the companion, which only adds files to a workspace (`.claude/`, `_tools/icm_*.py`, a `CLAUDE.md` pointer, one section in the root `CONTEXT.md`).

---

## Part 1 — Install

### 1.1 Preflight

Run and report each result; stop on a hard failure.

| Check | Command | Need |
|---|---|---|
| git | `git --version` | any (hard) |
| Python | `python3 --version` (Windows: `py -3 --version`) | 3.8+ (hard) |
| Claude Code | `claude --version` | any; 2.1.277+ also reads `AGENTS.md` natively, older versions rely on the `@AGENTS.md` pointer this setup writes |
| Existing installs | `ls -la ~/.claude/skills/icm-architect ~/.claude/skills/icm-claude-code` | see 1.2 / 1.4 |

On Windows, substitute `py -3` for `python3` everywhere below.

### 1.2 Install icm-architect (upstream, pinned)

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

### 1.3 Review the third-party code (do not skip)

It is code from the internet that will run on this machine. Read `SKILL.md` and run:
```
grep -nE "import (socket|subprocess|requests|http)|urllib\.request|os\.system|os\.popen|eval\(|exec\(|rmtree|unlink\(|os\.remove" ~/.claude/skills/icm-architect/scripts/*.py
```
At the pinned commit this prints nothing: the four scripts are standard-library only, make no network calls and delete nothing; they write only `_index.md`, a `--graph` file and `viz.html`. One thing to know: `viz.html` loads cytoscape and marked from cdn.jsdelivr.net when opened in a browser. If the grep prints anything, or the SHA in 1.2 differs, stop and show the person.

### 1.4 Install icm-claude-code (embedded)

1. Make sure this spec is a file on disk. If the person attached or named it, use that path. If it was pasted into chat, write it to `/tmp/icm-setup.md` byte for byte first.
2. If `~/.claude/skills/icm-claude-code/` exists, stop and ask (rename it to `icm-claude-code.bak-<date>` with their yes, then continue).
3. Save this extractor as `/tmp/icm_extract.py` (it is short; copy it exactly):

```python
#!/usr/bin/env python3
"""Write every FILE block of the setup spec under DEST, verifying each SHA-256. Refuses to overwrite."""
import hashlib, re, stat, sys
from pathlib import Path

spec, dest = Path(sys.argv[1]), Path(sys.argv[2]).expanduser()
text = spec.read_text(encoding="utf-8").replace("\r\n", "\n")
pat = re.compile(r"^<!-- FILE: (\S+) sha256=([0-9a-f]{64}) -->\n~~~~[^\n]*\n(.*?)^~~~~$", re.M | re.S)
blocks = pat.findall(text)
if not blocks:
    sys.exit("no FILE blocks found: is this the right file?")
bad = []
for rel, want, body in blocks:
    if rel.startswith(("/", "~")) or ".." in Path(rel).parts:
        sys.exit(f"refusing unsafe path {rel}")
    if hashlib.sha256(body.encode("utf-8")).hexdigest() != want:
        bad.append(rel)
if bad:
    sys.exit("hash mismatch, nothing written (the spec was altered in transit): " + ", ".join(bad))
for rel, _, body in blocks:
    out = dest / rel
    if out.exists():
        sys.exit(f"exists, nothing more written: {out}")
for rel, want, body in blocks:
    out = dest / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(body.encode("utf-8"))
    if out.suffix == ".py":
        out.chmod(out.stat().st_mode | stat.S_IXUSR)
    print(f"{want[:12]}  {out}")
print(f"{len(blocks)} files written")
```

4. Run: `python3 -I /tmp/icm_extract.py <path-to-this-spec> ~/.claude/skills/`
   Expected: `12 files written`. A hash mismatch means the spec was changed on the way (an editor trimming whitespace, a paste that reflowed lines): get the original file from the person; do not hand-fix.
5. Delete `/tmp/icm_extract.py` (and `/tmp/icm-setup.md` if you made it).

### 1.5 Self-test

```
python3 -I ~/.claude/skills/icm-claude-code/scripts/selftest.py --links ~/.claude/skills/icm-architect/scripts/links.py
```
Expected: `20/20 passed`. It builds a throwaway two-stage workspace in the temp folder, wires it, checks that the gate blocks stage 02 until stage 01's `check.md` says `pass`, that branches (`03a_`/`03b_`) work, that status and budget report correctly, and that icm-architect's link checker accepts the wired workspace. It deletes the workspace afterwards. Any FAIL: stop and show the output.

Then confirm Claude Code sees both skills: start a new session (skills added mid-session may not be listed until then) and check that `icm-architect` and `icm-claude-code` both appear when you type `/` (or ask Claude Code which skills it has).

### 1.6 Report to the person

Keep it to this:
- icm-architect: installed at `<sha>`; code review result (1.3).
- icm-claude-code: N files, hashes verified; self-test X/X.
- Anything skipped or needing their decision.
- How to start: the four lines under Part 4, "Start".

Stop here. Do not build a workspace unless asked.

---

## Part 2 — The method, corrected and organised

Reference. The installed `icm-architect/SKILL.md` is the operational version; this is the same method in one place, checked against the paper and the repo.

### 2.1 Thesis

Replace orchestration code with a folder structure. One general agent reads the right small files at the right moment: numbered folders carry sequence, the hierarchy carries context scoping, plain Markdown carries state. A person can open any folder and see the state of the system. It is the same bet as Anthropic's "Don't Build Agents, Build Skills Instead" (Barry Zhang and Mahesh Murag, AI Engineer Code Summit, Dec 2025): a general agent plus folders of procedural knowledge loaded on demand, not a bespoke agent per domain. ICM extends that from packaging one capability to sequencing a whole workflow. It complements MCP: MCP connects the agent to tools and data; ICM decides what context it loads before it uses them.

### 2.2 Three primitives

- **Sequence**: numbered folders (`01_research`); each stage's `output/` is the next stage's input.
- **Shelf**: a folder of same-shaped files, each a copy of one template.
- **Catalog**: a small file that points down and stores no content: `AGENTS.md`, a `CONTEXT.md`, a script-generated `_index.md` or graph.

### 2.3 Five context layers

| Layer | File | Answers | Role | Size (paper / repo) |
|---|---|---|---|---|
| L0 | root `AGENTS.md` (+ one-line pointers: `CLAUDE.md` = `@AGENTS.md`) | Where am I? | catalog | ~800 / 300–800 tokens, < 60 lines |
| L1 | root `CONTEXT.md` | Where do I go? | catalog | ~300 / 200–500 |
| L2 | stage `CONTEXT.md` | What do I do? | **the control point** | 200–500 |
| L3 | `_shared/`, stage `references/` | What rules apply? | factory, stable across runs | 500–2,000 |
| L4 | `output/`, run artifacts | What am I working with? | product, new every run | varies |

One stage's full load (L0 + L2 + its L3 and L4 inputs) stays at roughly 2,000–8,000 tokens; the paper contrasts 30,000–50,000 for a monolithic everything-prompt. Prevent the load, don't compress it after.

### 2.4 Ten invariants

Defaults, not dogma: break one on purpose and write why in the nearest `CONTEXT.md` or `AGENTS.md`.

1. **One folder, one job**, stated inside the folder.
2. **Small, stable entry file**: `AGENTS.md` routes and holds no content; other tools get a one-line pointer, never a copy.
3. **Numbering encodes order**: `01_`, `02_`; reordering is a rename.
4. **Every working folder has a contract** (`CONTEXT.md`): Inputs as exact backticked paths split Working (this run) / Reference (every run), a "Do NOT load" line, a short numbered Process whose step 1 is "if an input is missing or empty, stop and say which", Outputs, exactly one Check.
5. **Factory vs product**: references constrain, inputs get transformed; they never mix.
6. **Every step ends at a check**: a person, a script, or a small model. Non-person checks write `output/check.md`, line 1 `pass` or `fail: <why>`; a fail stops the run. (With icm-claude-code, person checks write it too: Part 3, item 10.)
7. **Load only what the step needs**: under ~8,000 tokens.
8. **Plain text, linkable, queryable**: Markdown + YAML frontmatter, one home per fact, relative links that resolve, wikilinks only in a declared Obsidian vault, first heading `# Name - job` so `grep -rm1 '^# ' .` maps the tree.
9. **Status lives on disk**: what exists, or one `status:` line in the file; generated indexes are rebuilt by script, never hand-edited.
10. **Instantiate by copying** from `_templates/`; scripts live in `_tools/`.

### 2.5 Forms (recipes over the primitives; they nest)

| Form | Built from | Reach for it when |
|---|---|---|
| Pipeline | a sequence | the same steps run again, one deliverable per run |
| Record library | a shelf of records, a status line each | the unit accumulates: client, person, session |
| Knowledge bundle | linked note shelves, often filled by a sequence from sources | the product is the knowledge; the *from sources* variant keeps speakers' words verbatim and `quotes.py` fails any quote not found in its source |
| Context map | shelves of teams/processes/data linked by `consumes:` / `produces:` | the subject is an organisation |
| System map | shelves of nouns and verbs plus an impact index, filled by a gated audit sequence | a codebase or tree later agents will edit ("what else moves if I change X") |

An **Umbrella** is a composition, not a sixth form: one catalog over several pipelines, their shared shelf at the root.

### 2.6 Build mode

1. Extract the structure from dialogue, a few questions at a time: the repeating unit; one run start to finish and where they pause to check (pauses = stage boundaries, "I always check X before Y" = checks); what stays the same (factory) vs what is new each run (product); what leaves as "done"; who else needs to find it without asking.
2. Climb the ladder only as far as needed: chat, then a saved prompt or skill, then folders. If the job fits one saved prompt, say so and build nothing.
3. Pick the smallest form, or compose forms.
4. Scaffold only stages that exist today; three real stages beat seven imagined. Copy templates and needed scripts.
5. Write contracts: `AGENTS.md`, its pointers, root `CONTEXT.md`, a `CONTEXT.md` per working folder, `setup/questionnaire.md` if the factory is configured per user.
6. Walk test (2.8).

### 2.7 Restructure mode

1. Inventory read-only: what each area is, last touched, what refers to it.
2. Find the hidden form: the mess usually holds a real pipeline, library or map that grew without a skeleton. Extract it.
3. Classify every file: Catalog / Contract / Factory / Product / Dead (Dead goes to `_archive/`, never deleted).
4. Find every referrer before proposing a move: links, `../` paths, symlinks, and outside consumers (other repos, CI, cron, agent configs). Outside consumers come from the owner, not a disk crawl. A file with a live referrer stays, or moves with every referrer updated in the same change.
5. Approval gate: target tree plus a migration table: Old path | New path | Role | Referrers | Case-collision warning. Wait for sign-off.
6. Migrate: confirm git or a backup first; check case-folded collisions (on macOS/Windows a rename to `CONTEXT.md` silently overwrites `context.md`); copy, verify count and hashes (zipped office files: compare unzipped content), update referrers, dedupe to one home, keep the blank template apart from the filled deployment, then remove originals.
7. Walk test, plus: every pre-existing reference still resolves (`python3 -I _tools/links.py`).

### 2.8 Walk test (cold agent, no memory)

- Root: *where am I* and *where do I go for task X* within `AGENTS.md` plus at most two reads.
- Any working folder: contract names exact inputs, the one job, outputs, the check.
- Status stated purely from disk, `check.md` verdicts included (`/icm-status`).
- No routing file carries content; no fact lives in two places.
- `links.py` passes.
- One contract plus its inputs stays under ~8,000 tokens (`icm_budget.py`).
- Every broken invariant is explained where it breaks.
- The form's own checks (System map: answer "what is X" and "what moves if X changes" from the map entry plus one card).

### 2.9 Where ICM loses

Real-time multi-agent collaboration, high-concurrency multi-user serving, and automated branching on mid-pipeline model decisions need framework code (LangGraph, AutoGen and the like). Error recovery in ICM is manual: edit the output, re-run the stage. Branching is a person's choice between `03a_` and `03b_`. It fits sequential, checked, repeatable work.

### 2.10 How strong the evidence is

The paper's evidence is practitioner reports, not a benchmark: an invite-only community of 52 members, self-reported and informal; 30 of the 33 who ran multi-stage workspaces reported a U-shaped editing pattern (heavy edits at the first and last stages, light in the middle); all testing used one model family (Claude Opus 4.6 / Sonnet 4.6); no controlled comparison against a monolithic prompt. The structural arguments (lost-in-the-middle degradation, tool-definition bloat) are well sourced; the claim that ICM beats alternatives on quality is untested.

---

## Part 3 — What changed from the source PDF

The PDF was a Gemini summary of the paper and repo. Checked against both and against the Claude Code docs:

1. **Invariants are defaults, not "non-negotiable."** The repo says break one deliberately and document why where it breaks.
2. **`CLAUDE.md` must import, not instruct.** "See AGENTS.md" in words means Claude only reads it if it decides to. Use a `CLAUDE.md` containing `@AGENTS.md`. Claude Code 2.1.277+ reads `AGENTS.md` natively, but only when there is no `CLAUDE.md`; once a `CLAUDE.md` exists, the import is what loads it.
3. **Never name a stage contract `CLAUDE.md`.** Claude Code auto-loads a subfolder's `CLAUDE.md` when it touches files there, which defeats explicit routing. Contracts stay `CONTEXT.md` and are loaded on purpose.
4. **Umbrella is a composition**, not a sixth form.
5. **Missing from the PDF, now included:** the "Do NOT load" line; "stop if an input is missing" as process step 1; the `examples/` folder (one real input, one good output); the hardening rules (fold a stage nobody edits, script a check that never fails, split a contract that keeps growing); the over-structuring ladder; the Knowledge-bundle-from-sources variant with quote verification; "confirm git or a backup before migrating"; hash parity for zipped office files; System map as an audit pipeline.
6. **Evidence was overstated.** "Tested across 52 users" is an informal, self-reported community on one model family, with no controlled comparison (2.10).
7. **Truncated text restored.** Several lines in the PDF were cut off mid-sentence (mission, mental models, Catalog bullet, template lines); the full wording comes from the repo.
8. **Token budgets reconciled.** The PDF's L0 ~800 / L1 ~300 are the paper's figures (where L0 was `CLAUDE.md`); the repo has since moved the entry file to `AGENTS.md` and gives ranges. Both are in 2.3.
9. **Templates are not hand-copied from the PDF.** The repo's `assets/templates/` (14 files) are installed instead; its default layout puts stages under `stages/`, and the companion tools find stages at the root or under `stages/`.
10. **Deliberate extension, documented:** in wired workspaces a person's check also leaves `output/check.md` (`pass: approved by <name> <date>`), so the gate and status can read every verdict from disk. `wire.py` writes this into the root `CONTEXT.md` as a "Gate records" section, per the break-it-on-purpose rule.
11. **Added: Claude Code enforcement**, which the PDF only described: the gate hook, forked per-stage runs, the checker subagent, status on session start, budget measurement, and `ask` rules on the factory and on verdict files (Part 4).

---

## Part 4 — Using it

### Start

- New workflow: open Claude Code in an empty folder and say *"ICM this: <describe the recurring work>"*. icm-architect interviews, picks the form, scaffolds, runs the walk test.
- Existing mess: *"Restructure this folder into an ICM workspace."* Nothing moves before you approve the migration table.
- Then: *"Wire this ICM for Claude Code."* (icm-claude-code: shows a dry run, asks, wires.) Restart Claude Code from the workspace root.
- Run: `/icm-run 01 [notes]` → review the output → `/icm-check 01` (script or model check) or `/icm-check 01 pass` / `/icm-check 01 fail: <why>` (your verdict) → `/icm-run 02` …

### What enforces what (in a wired workspace)

| You do | What happens |
|---|---|
| Start or resume a session | SessionStart hook prints one status line per sequence into Claude's context |
| `/icm-run NN` | a forked subagent with no conversation history reads `AGENTS.md`, the stage contract and its listed inputs only, writes outputs, stops before the check |
| Claude tries to write stage N+1 output early | `icm_gate.py` blocks it (exit 2) and tells Claude which verdict is missing |
| `/icm-check NN` | runs the contract's script, or sends criteria + output paths to `icm-checker` (haiku, read-only), or lists what you should review |
| Any write to `_shared/`, `_templates/` or a `check.md` | Claude Code asks you first |
| `/icm-status` | status from disk; add "and the budget" for per-stage token load |

Limits: the gate watches Claude Code's file-edit tools, not shell redirects; `ICM_GATE=off` in Claude Code's environment disables it for that session; for unattended script/model-checked runs, remove the `Edit(**/output/check.md)` ask rule from `.claude/settings.json`.

### Updating

`git -C ~/.claude/skills/icm-architect fetch && git -C ~/.claude/skills/icm-architect log --oneline HEAD..origin/main` → read the changes → check out the new commit → repeat 1.3 and 1.5. The companion has no network dependency; replace it by re-running 1.4 with a newer spec.

---

## Sources

- Van Clief & McDermott, *Interpretable Context Methodology: Folder Structure as Agentic Architecture*, arXiv:2603.16021 (Mar 2026): https://arxiv.org/abs/2603.16021
- RinDig/icm-architect (MIT), pinned at `8bc2f5610d3843b3ffa31a142effe6b6337fef3c`: https://github.com/RinDig/icm-architect
- Zhang & Murag, *Don't Build Agents, Build Skills Instead*, AI Engineer Code Summit (Dec 2025): https://www.ai.engineer/talks/CEvIs9y1uog-agent-skills
- Anthropic Engineering, *Code execution with MCP* (Jones & Kelly, Nov 2025): https://www.anthropic.com/engineering/code-execution-with-mcp
- Liu et al., *Lost in the Middle: How Language Models Use Long Contexts* (TACL 2024)
- Claude Code docs: memory and AGENTS.md https://code.claude.com/docs/en/memory · skills https://code.claude.com/docs/en/skills · subagents https://code.claude.com/docs/en/sub-agents · hooks https://code.claude.com/docs/en/hooks · permissions https://code.claude.com/docs/en/permissions

---

## Appendix — embedded files

Installed by the extractor in 1.4 under `~/.claude/skills/`. Do not edit here; each block's SHA-256 is checked.

<!-- FILE: icm-claude-code/SKILL.md sha256=ae97b9d4ea74161809d708755ce1629ea4f20f107f1702177d33aef861b9af05 -->
~~~~markdown
---
name: icm-claude-code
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
~~~~

<!-- FILE: icm-claude-code/scripts/wire.py sha256=f6e00ba9a8e2c7899ea9b6975e1c8cfbe53ee9e1ab9870e926a8c09a143d9320 -->
~~~~python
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

HERE = Path(__file__).resolve().parent.parent  # the icm-claude-code skill folder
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
~~~~

<!-- FILE: icm-claude-code/scripts/selftest.py sha256=405852b5be64b6f9fa3e3c87162688ea9b3c8f5031f28054694bc4bc3422829d -->
~~~~python
#!/usr/bin/env python3
"""Self-test for icm-claude-code: builds a throwaway two-stage workspace, wires it, exercises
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
~~~~

<!-- FILE: icm-claude-code/scripts/icm_status.py sha256=3aac921f924cfb15c2daf9cbcda51758c31b71b2c91058add9a428172c5ad04f -->
~~~~python
#!/usr/bin/env python3
"""Report ICM pipeline status from what exists on disk. Never writes anything.

    python -I _tools/icm_status.py [ROOT] [--brief]

ROOT defaults to the folder that holds _tools/. A stage is any folder named NN_name or NNx_name
(01_research, 03a_long-form) outside dot-folders, _archive/, _templates/ and node_modules/.
Stages that share a parent form one sequence. For each stage:

  not started     output/ holds nothing but check.md/.gitkeep
  awaiting check  output/ has files, no check.md
  pass / FAIL     first non-empty line of output/check.md starts with pass / fail
  (edited after check)  an output file is newer than check.md: fine, just visible

--brief prints one line per sequence (for a SessionStart hook) and always exits 0.
Otherwise exit 1 if any stage has FAIL.
Standard library only.
"""
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

STAGE = re.compile(r"^(\d{2})([a-z]?)_")
SKIP = {"_archive", "_templates", "node_modules", "raw"}
IGNORE = {"check.md", ".gitkeep"}
MAX_DEPTH = 4


def find_stages(root):
    seqs = {}

    def walk(d, depth):
        if depth > MAX_DEPTH:
            return
        try:
            kids = sorted(p for p in d.iterdir() if p.is_dir())
        except OSError:
            return
        for k in kids:
            if k.name.startswith(".") or k.name in SKIP or k.name == "output":
                continue
            if STAGE.match(k.name):
                seqs.setdefault(d, []).append(k)
            walk(k, depth + 1)

    walk(root, 0)
    return seqs


def verdict(stage):
    out = stage / "output"
    files = []
    if out.is_dir():
        files = [p for p in out.rglob("*") if p.is_file() and p.name not in IGNORE
                 and not any(part.startswith(".") for part in p.relative_to(out).parts)]
    chk = out / "check.md"
    if chk.is_file():
        first = next((l.strip() for l in chk.read_text(encoding="utf-8", errors="replace").splitlines()
                      if l.strip()), "")
        low = first.lower()
        if low.startswith("pass"):
            state = "pass"
        elif low.startswith("fail"):
            state = "FAIL" + (": " + first.split(":", 1)[1].strip() if ":" in first else "")
        else:
            state = "check.md unreadable (first line must be pass or fail: <why>)"
        if files and max(p.stat().st_mtime for p in files) > chk.stat().st_mtime + 1:
            state += " (edited after check)"
        return state, files
    return ("awaiting check" if files else "not started"), files


def main(argv):
    brief = "--brief" in argv
    args = [a for a in argv if not a.startswith("--")]
    root = Path(args[0]).resolve() if args else Path(__file__).resolve().parent.parent
    seqs = find_stages(root)
    if not seqs:
        print(f"ICM status: no numbered stage folders under {root.name}/")
        return 0
    failed = False
    lines = []
    for parent in sorted(seqs):
        rel = parent.relative_to(root).as_posix()
        label = "./" if rel == "." else rel + "/"
        rows, nxt = [], None
        results = {s: verdict(s) for s in seqs[parent]}
        passed_nums = {STAGE.match(s.name).group(1) for s, (st, _) in results.items() if st.startswith("pass")}
        for s in seqs[parent]:
            state, files = results[s]
            m = STAGE.match(s.name)
            if m.group(2) and state == "not started" and m.group(1) in passed_nums:
                state = "skipped (branch not taken)"
            failed |= state.startswith("FAIL")
            rows.append((s.name, state, len(files)))
            if nxt is None and not state.startswith(("pass", "skipped")):
                nxt = (s.name, state)
        if brief:
            done = sum(1 for r in rows if r[1].startswith(("pass", "skipped")))
            tail = "all stages passed" if nxt is None else f"next: {nxt[0]} ({nxt[1]})"
            lines.append(f"ICM {label}: {done}/{len(rows)} stages done; {tail}")
        else:
            lines.append(f"Sequence {label}")
            w = max(len(r[0]) for r in rows)
            for name, state, n in rows:
                lines.append(f"  {name.ljust(w)}  {state}  [{n} file{'s' if n != 1 else ''}]")
            if nxt is None:
                lines.append("  -> all stages passed")
            elif nxt[1] == "not started":
                lines.append(f"  -> next: run {nxt[0]}")
            elif nxt[1].startswith("FAIL"):
                lines.append(f"  -> fix {nxt[0]}: edit its output or inputs, re-run, re-check")
            else:
                lines.append(f"  -> next: check {nxt[0]} (its Check section says who)")
    print("\n".join(lines))
    return 1 if failed and not brief else 0  # --brief feeds a hook: always exit 0 so the text reaches Claude


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
~~~~

<!-- FILE: icm-claude-code/scripts/icm_budget.py sha256=dc3de3a2dc5b07eb647c1a0da861473678a0199844762b6af8abb40498fcda2a -->
~~~~python
#!/usr/bin/env python3
"""Estimate the context one ICM stage loads, and flag stages over budget.

    python -I _tools/icm_budget.py [STAGE_DIR ...] [--root ROOT] [--max 8000]

With no STAGE_DIR, measures every NN_name stage under ROOT (default: the folder that holds
_tools/). A stage's load is: root AGENTS.md + root CONTEXT.md + the stage's CONTEXT.md + every
backticked path in list items under its "## Inputs" heading (a folder counts all text files in
it; a path that does not exist yet counts 0 and is marked "not yet produced"). Items that say
"do not load" are skipped. Paths resolve against the stage folder first, then ROOT.

Tokens are estimated as characters / 4: a rough English-text heuristic, good enough to catch a
stage that is 3x over, not to bill by. Exit 1 if any stage exceeds --max. Standard library only.
"""
import argparse
import glob
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

STAGE = re.compile(r"^(\d{2})([a-z]?)_")
SKIP = {"_archive", "_templates", "node_modules", "raw"}
TICK = re.compile(r"`([^`\s]+)`")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
TEXT_EXT = {".md", ".txt", ".csv", ".json", ".yaml", ".yml", ".html", ".xml", ".tsv", ".py", ""}


def tokens(path):
    try:
        return len(path.read_text(encoding="utf-8", errors="replace")) // 4
    except OSError:
        return 0


def inputs(contract):
    """Backticked paths in list items under the Inputs heading (not inside fences)."""
    out, in_inputs, level, fence = [], False, 0, False
    for line in contract.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
            continue
        if fence:
            continue
        h = HEADING.match(line)
        if h:
            if in_inputs and len(h.group(1)) <= level:
                in_inputs = False
            if h.group(2).strip().lower().startswith("inputs"):
                in_inputs, level = True, len(h.group(1))
            continue
        s = line.strip()
        if in_inputs and s[:2] in ("- ", "* ") and "not load" not in s.lower():
            out += [p for p in TICK.findall(s) if "{" not in p and not p.startswith(("http:", "https:"))]
    return out


def resolve(p, stage, root):
    p = p.rstrip("/")
    for base in (stage, root):
        hits = [Path(h) for h in glob.glob(str(base / p))] if any(c in p for c in "*?[") else []
        cand = base / p
        if hits:
            return hits
        if cand.exists():
            return [cand]
    return []


def files_in(paths):
    for p in paths:
        if p.is_dir():
            for f in sorted(p.rglob("*")):
                if f.is_file() and f.suffix.lower() in TEXT_EXT and f.name != "check.md" \
                        and not any(part.startswith(".") for part in f.parts):
                    yield f
        elif p.is_file():
            yield p


def measure(stage, root):
    rows = []
    for name in ("AGENTS.md", "CONTEXT.md"):
        f = root / name
        if f.is_file():
            rows.append((name, tokens(f)))
    contract = stage / "CONTEXT.md"
    if not contract.is_file():
        return None
    rows.append((f"{stage.name}/CONTEXT.md", tokens(contract)))
    seen = {(root / "AGENTS.md").resolve(), (root / "CONTEXT.md").resolve(), contract.resolve()}
    for raw in inputs(contract):
        found = resolve(raw, stage, root)
        if not found:
            rows.append((f"{raw}  (not yet produced)", 0))
            continue
        n = 0
        for f in files_in(found):
            if f.resolve() not in seen:
                seen.add(f.resolve())
                n += tokens(f)
        rows.append((raw, n))
    return rows


def all_stages(root):
    found = []
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root).parts
        if p.is_dir() and STAGE.match(p.name) and len(rel) <= 4 \
                and not any(x.startswith(".") or x in SKIP or x == "output" for x in rel):
            found.append(p)
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("stages", nargs="*")
    ap.add_argument("--root")
    ap.add_argument("--max", type=int, default=8000)
    a = ap.parse_args()
    root = Path(a.root).resolve() if a.root else Path(__file__).resolve().parent.parent
    stages = [Path(s).resolve() for s in a.stages] or all_stages(root)
    over = False
    for st in stages:
        rows = measure(st, root)
        if rows is None:
            print(f"{st.name}: no CONTEXT.md, skipped")
            continue
        total = sum(n for _, n in rows)
        flag = "OVER" if total > a.max else "ok"
        over |= total > a.max
        print(f"{st.relative_to(root).as_posix()}: ~{total} tokens [{flag}, budget {a.max}]")
        for name, n in rows:
            print(f"    {n:>7}  {name}")
    if over:
        print("\nOver budget: split the stage, tighten its Inputs, or push detail into an L3 file "
              "the contract points at instead of inlining.")
    return 1 if over else 0


if __name__ == "__main__":
    sys.exit(main())
~~~~

<!-- FILE: icm-claude-code/scripts/icm_gate.py sha256=ee12c02e93ace76387e3fdefc5ee0900166d1c8bf8160c69c261eb4ad5b98888 -->
~~~~python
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
~~~~

<!-- FILE: icm-claude-code/assets/claude/settings.json sha256=709dec5e600fc66b6e44a0c14838097dedaa7318239d3766d5b004e6e77218e7 -->
~~~~json
{
  "permissions": {
    "ask": [
      "Edit(**/_shared/**)",
      "Edit(**/_templates/**)",
      "Edit(**/output/check.md)"
    ]
  },
  "hooks": {
    "SessionStart": [
      {
        "matcher": "startup|resume|clear|compact",
        "hooks": [
          {
            "type": "command",
            "command": "python3 -I \"$CLAUDE_PROJECT_DIR\"/_tools/icm_status.py --brief",
            "timeout": 20
          }
        ]
      }
    ],
    "PreToolUse": [
      {
        "matcher": "Write|Edit|MultiEdit|NotebookEdit",
        "hooks": [
          {
            "type": "command",
            "command": "python3 -I \"$CLAUDE_PROJECT_DIR\"/_tools/icm_gate.py",
            "timeout": 10
          }
        ]
      }
    ]
  }
}
~~~~

<!-- FILE: icm-claude-code/assets/claude/skills/icm-run/SKILL.md sha256=f986380002dfa474b5079bbf61a5b0a8b26e2711efb39b741f324b3d534d03e1 -->
~~~~markdown
---
name: icm-run
description: Run one stage of this ICM workspace in a fresh, scoped context, e.g. /icm-run 02 or /icm-run 01 <notes for this run>. Loads only the stage contract and the inputs it lists, writes the outputs, then stops before the check.
argument-hint: <NN> [notes for this run]
disable-model-invocation: true
context: fork
agent: general-purpose
background: false
---

# Run one ICM stage

Request: `$ARGUMENTS`. The first token is the stage number (`02`, `03b`); anything after it is the person's notes for this run.

You start with no memory of the conversation. The files are the state. Work from the workspace root (the folder that holds `AGENTS.md` and `_tools/`).

1. Read `AGENTS.md`. Read nothing else at the root.
2. Run `python3 -I _tools/icm_status.py`. Find the stage folder named `<number>_...`. If the number has variants (`03a_`, `03b_`) and the request did not name one, stop and ask which branch. If the stage before it has not passed, stop and report that.
3. Read that stage's `CONTEXT.md`, then exactly the files listed under its `## Inputs`. Do not read anything under "Do NOT load", other stages' `references/`, earlier runs, or the whole `_shared/` folder. If an input is missing or empty, stop and say which.
4. Do the `## Process` steps in order. A step that names a command: run it from the workspace root. If a step needs a decision only the person can make and the notes above do not make it, stop and return the question.
5. Write each output exactly where `## Outputs` says. Markdown outputs start with YAML frontmatter: `status: draft`, `stage: NN`, `updated: YYYY-MM-DD`.
6. Stop. Do not run the check, write `check.md`, or start another stage. Do not edit `_shared/`, `_templates/`, `references/`, or any other stage's files; if the work seems to need that, stop and say why.

Return, in this order: the stage you ran, every file you wrote, anything you could not do, and the next command: `/icm-check <NN>`.
~~~~

<!-- FILE: icm-claude-code/assets/claude/skills/icm-check/SKILL.md sha256=209848c24e26dc6d925e5373e18c04784cdc12528d1ee6820e81196aa104a9f9 -->
~~~~markdown
---
name: icm-check
description: Run or record the check gate of one ICM stage and write the verdict to its output/check.md, e.g. /icm-check 02, /icm-check 02 pass, /icm-check 02 fail: intro runs long.
argument-hint: <NN> [pass | fail: <why>]
disable-model-invocation: true
---

# Check one ICM stage

Request: `$ARGUMENTS`. The first token is the stage number; the rest, if any, is the person's verdict.

1. Find the stage folder named `<number>_...` at the workspace root or under `stages/`. Read only its `CONTEXT.md` sections `## Outputs` and `## Check`.
2. **The person gave a verdict** (the rest starts with `pass` or `fail`): write `output/check.md` in that stage:
   - line 1: `pass: approved by person YYYY-MM-DD` for a bare `pass`, otherwise their words as given (`fail: <why>`)
   - line 2: `checked-by: person`
   Then go to step 4.
3. **No verdict given**: do what the `## Check` section names.
   - **Person**: write nothing. List the files to open and the pass criteria word for word, then say: reply `/icm-check <NN> pass` or `/icm-check <NN> fail: <why>`. Stop.
   - **Script**: run the named command from the workspace root. Exit 0 with no reported failure is `pass`; otherwise `fail: <first error line>`. Write `output/check.md`: the verdict line, `checked-by: script`, `command: <command>`, then the last 20 lines of output in a fenced block.
   - **Small model**: invoke the `icm-checker` subagent with only the pass criteria (verbatim) and the output file paths. Write `output/check.md`: its first line, `checked-by: icm-checker`, then its criterion lines.
   - **Vague check** ("review it", no criteria): do not invent criteria. Say the contract needs a concrete check and stop.
4. Run `python3 -I _tools/icm_status.py --brief` and report it. On `fail`, say what failed and stop; fix nothing unless asked.

The verdict file is the gate: the next stage's outputs cannot be written until this stage's `check.md` starts with `pass`.
~~~~

<!-- FILE: icm-claude-code/assets/claude/skills/icm-status/SKILL.md sha256=3d942aa6e3d703618ce6da3d11c5aed92dcbfc4a603ccec02b78ffd17ee46e97 -->
~~~~markdown
---
name: icm-status
description: Report where this ICM workspace's pipeline stands (which stages ran, passed, failed or await a check) and how much context each stage loads. Use for "status", "where are we", "what's next" in an ICM workspace.
allowed-tools:
  - Bash(python3 -I _tools/icm_status.py)
  - Bash(python3 -I _tools/icm_status.py *)
  - Bash(python3 -I _tools/icm_budget.py)
  - Bash(python3 -I _tools/icm_budget.py *)
---

# ICM status

1. Run `python3 -I _tools/icm_status.py` from the workspace root. Status comes from disk only: never from memory of this conversation.
2. If the person asked about size or context, also run `python3 -I _tools/icm_budget.py`.
3. Report the table as printed, then one line: the next command (`/icm-run NN` for a stage not started, `/icm-check NN` for one awaiting its check, or what to fix for a failed one).
~~~~

<!-- FILE: icm-claude-code/assets/claude/agents/icm-checker.md sha256=a04a2eb7acceb676ecf56c98f46e878ff802ae0d754a4abcb01d5b62b1f35d84 -->
~~~~markdown
---
name: icm-checker
description: Independent small-model verifier for an ICM stage gate. Given pass criteria and output file paths, reads only those files and returns pass or fail with evidence. Use for check gates of type "small model" or "verifier model".
tools: Read, Glob, Grep
model: haiku
---

You verify one stage's output against criteria someone else wrote. You did not produce the output and have no stake in it passing.

Read only the files you were given. Judge each criterion on its own, from the text alone.

Reply format, nothing else:

```
pass
- [x] <criterion> | <evidence: file:line or a quote under 15 words>
```

or

```
fail: <the first criterion that failed, and why, in one sentence>
- [x] <criterion that held> | <evidence>
- [ ] <criterion that failed> | <evidence>
```

Rules:
- One unmet criterion means `fail`.
- A criterion that cannot be tested from the files ("feels engaging") is a fail: `fail: criterion not testable: <criterion>`.
- A missing or empty output file is a fail.
- Do not rewrite, suggest edits, or soften the verdict.
~~~~

<!-- FILE: icm-claude-code/assets/claude/rules/icm-stages.md sha256=9fa9eb60dc7625e133d5dde465d8f11dc5ad91620b806532e2eeb86bab99b139 -->
~~~~markdown
---
paths:
  - "**/[0-9][0-9]_*/**"
  - "**/[0-9][0-9][a-z]_*/**"
---

# ICM stage folders

- A numbered folder is one stage with one job. Its `CONTEXT.md` is the contract: read it before writing anything in the folder, and load only the inputs it lists.
- A stage writes only to its own `output/`. Factory files (`_shared/`, `_templates/`, `references/`) change only when the person asks.
- Every stage ends at its check; the verdict lives in `output/check.md` (`pass` or `fail: <why>` on line 1). Never write a person's verdict for them.
- Prefer `/icm-run NN` then `/icm-check NN` to running a stage ad hoc.
~~~~

