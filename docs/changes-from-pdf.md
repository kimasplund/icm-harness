# What changed from the source PDF

The PDF was a Gemini summary of the paper and repo. Checked against both and against the Claude Code docs:

1. **Invariants are defaults, not "non-negotiable."** The repo says break one deliberately and document why where it breaks.
2. **`CLAUDE.md` must import, not instruct.** "See AGENTS.md" in words means Claude only reads it if it decides to. Use a `CLAUDE.md` containing `@AGENTS.md`. Claude Code 2.1.277+ reads `AGENTS.md` natively, but only when there is no `CLAUDE.md`; once a `CLAUDE.md` exists, the import is what loads it.
3. **Never name a stage contract `CLAUDE.md`.** Claude Code auto-loads a subfolder's `CLAUDE.md` when it touches files there, which defeats explicit routing. Contracts stay `CONTEXT.md` and are loaded on purpose.
4. **Umbrella is a composition**, not a sixth form.
5. **Missing from the PDF, now included:** the "Do NOT load" line; "stop if an input is missing" as process step 1; the `examples/` folder (one real input, one good output); the hardening rules (fold a stage nobody edits, script a check that never fails, split a contract that keeps growing); the over-structuring ladder; the Knowledge-bundle-from-sources variant with quote verification; "confirm git or a backup before migrating"; hash parity for zipped office files; System map as an audit pipeline.
6. **Evidence was overstated.** "Tested across 52 users" is an informal, self-reported community on one model family, with no controlled comparison ([method.md](method.md), "How strong the evidence is").
7. **Truncated text restored.** Several lines in the PDF were cut off mid-sentence (mission, mental models, Catalog bullet, template lines); the full wording comes from the repo.
8. **Token budgets reconciled.** The PDF's L0 ~800 / L1 ~300 are the paper's figures (where L0 was `CLAUDE.md`); the repo has since moved the entry file to `AGENTS.md` and gives ranges. Both are in [method.md](method.md).
9. **Templates are not hand-copied from the PDF.** The repo's `assets/templates/` (14 files) are installed instead; its default layout puts stages under `stages/`, and the companion tools find stages at the root or under `stages/`.
10. **Deliberate extension, documented:** in wired workspaces a person's check also leaves `output/check.md` (`pass: approved by <name> <date>`), so the gate and status can read every verdict from disk. `wire.py` writes this into the root `CONTEXT.md` as a "Gate records" section, per the break-it-on-purpose rule.
11. **Added: Claude Code enforcement**, which the PDF only described: the gate hook, forked per-stage runs, the checker subagent, status on session start, budget measurement, and `ask` rules on the factory and on verdict files ([usage.md](usage.md)).

## Sources

- Van Clief & McDermott, *Interpretable Context Methodology: Folder Structure as Agentic Architecture*, arXiv:2603.16021 (Mar 2026): https://arxiv.org/abs/2603.16021
- RinDig/icm-architect (MIT), pinned at `8bc2f5610d3843b3ffa31a142effe6b6337fef3c`: https://github.com/RinDig/icm-architect
- Zhang & Murag, *Don't Build Agents, Build Skills Instead*, AI Engineer Code Summit (Dec 2025): https://www.ai.engineer/talks/CEvIs9y1uog-agent-skills
- Anthropic Engineering, *Code execution with MCP* (Jones & Kelly, Nov 2025): https://www.anthropic.com/engineering/code-execution-with-mcp
- Liu et al., *Lost in the Middle: How Language Models Use Long Contexts* (TACL 2024)
- Claude Code docs: memory and AGENTS.md https://code.claude.com/docs/en/memory · skills https://code.claude.com/docs/en/skills · subagents https://code.claude.com/docs/en/sub-agents · hooks https://code.claude.com/docs/en/hooks · permissions https://code.claude.com/docs/en/permissions
