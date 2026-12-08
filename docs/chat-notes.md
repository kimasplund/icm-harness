# Design notes

From the claude.ai chat where this was built (2026-12-08). Condensed.

## Origin

The source was an "ICM Agent Manual" PDF, which turned out to be a Gemini summary of a real, maintained repo, RinDig/icm-architect, which already packages the method as an Agent Skill and is more complete and current than the PDF. So instead of rebuilding the method from the PDF, the setup installs the upstream skill at a pinned commit, adds the Claude Code enforcement layer (this repo), and records the PDF's errors in [changes-from-pdf.md](changes-from-pdf.md).

The first version was a single self-installing spec (`source/ICM-Claude-Code-Setup.original.md`) carrying all 12 files with SHA-256 hashes. It still works on its own, but it installs the skill under the old name `icm-claude-code`. This repo replaces it: `SETUP.md` clones the repo instead of embedding files.

One deliberate change to the method: a person's approval is also written to `output/check.md` (`pass: approved by …`), so the gate can read every verdict from disk. `wire.py` records this in each workspace's root `CONTEXT.md`, which is how the method says a broken rule should be documented.

## Is this an improvement over agents?

For some work. It does not replace the agent (Claude Code is still the agent); it replaces the orchestration code around it (LangGraph graphs, CrewAI roles, custom loops, handoff logic).

**Wins:** every intermediate result is a file you can open and edit; each step loads ~2–8k tokens instead of 30–50k; a bad step is caught at its check before the next builds on it; no infrastructure, just a folder in git; changing the process means editing Markdown.

**Loses:** concurrent or real-time work; branching decided automatically mid-run (a person picks `03a_` vs `03b_`); automatic retries and fallbacks; many users on one pipeline.

| Instead of | Verdict |
|---|---|
| One big saved prompt | Better once the job has 3+ stages with checks. Worse for one-shot jobs. |
| A Claude Code skill | Works alongside one: a skill packages a capability, ICM sequences a workflow and can call skills inside stages. |
| Claude Code subagents | Uses them (per-stage run, checker) rather than competing. |
| LangGraph / CrewAI / AutoGen | Better for sequential, human-checked work. Worse for anything automated, concurrent or real-time. |

**How strong the evidence is:** weak. Self-reported experience from 52 community members on one Claude model family, with no controlled comparison. The reasoning behind it (long contexts degrade quality; loading everything wastes tokens) is well supported.

**Fits:** repeating, staged jobs with a review between steps, such as a book pipeline (outline → draft → edit → KDP package), recurring menu and social content, batch product listings, product docs. **Poor fits:** real-time loops with automated decisions such as trading systems; keep those in code. ICM can still organise their research and design notes. Suggested first trial: run one real repeating job (e.g. a book chapter) through it and compare the editing effort with the current approach.

## Name

`icm-harness`, for both the repo and the skill folder:

- It says what the layer does: icm-architect designs the workspace, this binds it to the agent's runtime (gate hook, per-stage runs, checks, status, budget), which is what "harness" usually means in agent tooling.
- It leaves room for hook adapters for other agents (Codex, Gemini CLI).
- It follows upstream's convention, where the repo root is the skill folder, so `git clone …/icm-harness ~/.claude/skills/icm-harness` installs it directly.
- The old name had to go: Anthropic's skill naming rules reserve the words "claude" and "anthropic", so `icm-claude-code` would be rejected when uploaded to the Claude apps.

Alternatives considered: `icm-gates` (undersells run/status/budget), `icm-runtime` (generic). Slash commands keep their `icm-` names.
