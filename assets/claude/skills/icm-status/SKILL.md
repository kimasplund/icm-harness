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
