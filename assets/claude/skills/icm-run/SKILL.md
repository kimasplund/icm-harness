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
5. Write each output exactly where `## Outputs` says, in the format the contract and its references give. The stage's format wins: add YAML frontmatter (`status: draft`, `stage: NN`, `updated: YYYY-MM-DD`) to a Markdown output only when that format allows it or gives none; never when it says the file holds nothing else, since the check may reject extra lines.
6. Stop. Do not run the check, write `check.md`, or start another stage. Do not edit `_shared/`, `_templates/`, `references/`, or any other stage's files; if the work seems to need that, stop and say why.

Return, in this order: the stage you ran, every file you wrote, anything you could not do, and the next command: `/icm-check <NN>`.
