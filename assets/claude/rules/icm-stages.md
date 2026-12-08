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
