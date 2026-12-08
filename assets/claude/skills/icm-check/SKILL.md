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
   - **Script**: run the named command from the workspace root. Exit 0 with no reported failure is `pass`; otherwise `fail: <first error line>`. Write `output/check.md`: the verdict line, `checked-by: script`, `command: <command>`, then the last 20 lines of output in a fenced block. If the command writes `output/check.md` itself, keep that file as it is and report it.
   - **Small model**: invoke the `icm-checker` subagent with only the pass criteria (verbatim) and the output file paths. Write `output/check.md`: its first line, `checked-by: icm-checker`, then its criterion lines.
   - **Vague check** ("review it", no criteria): do not invent criteria. Say the contract needs a concrete check and stop.
4. Run `python3 -I _tools/icm_status.py --brief` and report it. On `fail`, say what failed and stop; fix nothing unless asked.

The verdict file is the gate: the next stage's outputs cannot be written until this stage's `check.md` starts with `pass`.
