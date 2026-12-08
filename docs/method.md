# The ICM method, corrected and organised

> Reference. Taken from Part 2 of the original setup spec (`source/ICM-Claude-Code-Setup.original.md`). The installed `icm-architect/SKILL.md` is the operational version.

## Thesis

Replace orchestration code with a folder structure. One general agent reads the right small files at the right moment: numbered folders carry sequence, the hierarchy carries context scoping, plain Markdown carries state. A person can open any folder and see the state of the system. It is the same bet as Anthropic's "Don't Build Agents, Build Skills Instead" (Barry Zhang and Mahesh Murag, AI Engineer Code Summit, Dec 2025): a general agent plus folders of procedural knowledge loaded on demand, not a bespoke agent per domain. ICM extends that from packaging one capability to sequencing a whole workflow. It complements MCP: MCP connects the agent to tools and data; ICM decides what context it loads before it uses them.

## Three primitives

- **Sequence**: numbered folders (`01_research`); each stage's `output/` is the next stage's input.
- **Shelf**: a folder of same-shaped files, each a copy of one template.
- **Catalog**: a small file that points down and stores no content: `AGENTS.md`, a `CONTEXT.md`, a script-generated `_index.md` or graph.

## Five context layers

| Layer | File | Answers | Role | Size (paper / repo) |
|---|---|---|---|---|
| L0 | root `AGENTS.md` (+ one-line pointers: `CLAUDE.md` = `@AGENTS.md`) | Where am I? | catalog | ~800 / 300–800 tokens, < 60 lines |
| L1 | root `CONTEXT.md` | Where do I go? | catalog | ~300 / 200–500 |
| L2 | stage `CONTEXT.md` | What do I do? | **the control point** | 200–500 |
| L3 | `_shared/`, stage `references/` | What rules apply? | factory, stable across runs | 500–2,000 |
| L4 | `output/`, run artifacts | What am I working with? | product, new every run | varies |

One stage's full load (L0 + L2 + its L3 and L4 inputs) stays at roughly 2,000–8,000 tokens; the paper contrasts 30,000–50,000 for a monolithic everything-prompt. Prevent the load, don't compress it after.

## Ten invariants

Defaults, not dogma: break one on purpose and write why in the nearest `CONTEXT.md` or `AGENTS.md`.

1. **One folder, one job**, stated inside the folder.
2. **Small, stable entry file**: `AGENTS.md` routes and holds no content; other tools get a one-line pointer, never a copy.
3. **Numbering encodes order**: `01_`, `02_`; reordering is a rename.
4. **Every working folder has a contract** (`CONTEXT.md`): Inputs as exact backticked paths split Working (this run) / Reference (every run), a "Do NOT load" line, a short numbered Process whose step 1 is "if an input is missing or empty, stop and say which", Outputs, exactly one Check.
5. **Factory vs product**: references constrain, inputs get transformed; they never mix.
6. **Every step ends at a check**: a person, a script, or a small model. Non-person checks write `output/check.md`, line 1 `pass` or `fail: <why>`; a fail stops the run. (With icm-harness, person checks write it too: [changes-from-pdf.md](changes-from-pdf.md), item 10.)
7. **Load only what the step needs**: under ~8,000 tokens.
8. **Plain text, linkable, queryable**: Markdown + YAML frontmatter, one home per fact, relative links that resolve, wikilinks only in a declared Obsidian vault, first heading `# Name - job` so `grep -rm1 '^# ' .` maps the tree.
9. **Status lives on disk**: what exists, or one `status:` line in the file; generated indexes are rebuilt by script, never hand-edited.
10. **Instantiate by copying** from `_templates/`; scripts live in `_tools/`.

## Forms (recipes over the primitives; they nest)

| Form | Built from | Reach for it when |
|---|---|---|
| Pipeline | a sequence | the same steps run again, one deliverable per run |
| Record library | a shelf of records, a status line each | the unit accumulates: client, person, session |
| Knowledge bundle | linked note shelves, often filled by a sequence from sources | the product is the knowledge; the *from sources* variant keeps speakers' words verbatim and `quotes.py` fails any quote not found in its source |
| Context map | shelves of teams/processes/data linked by `consumes:` / `produces:` | the subject is an organisation |
| System map | shelves of nouns and verbs plus an impact index, filled by a gated audit sequence | a codebase or tree later agents will edit ("what else moves if I change X") |

An **Umbrella** is a composition, not a sixth form: one catalog over several pipelines, their shared shelf at the root.

## Build mode

1. Extract the structure from dialogue, a few questions at a time: the repeating unit; one run start to finish and where they pause to check (pauses = stage boundaries, "I always check X before Y" = checks); what stays the same (factory) vs what is new each run (product); what leaves as "done"; who else needs to find it without asking.
2. Climb the ladder only as far as needed: chat, then a saved prompt or skill, then folders. If the job fits one saved prompt, say so and build nothing.
3. Pick the smallest form, or compose forms.
4. Scaffold only stages that exist today; three real stages beat seven imagined. Copy templates and needed scripts.
5. Write contracts: `AGENTS.md`, its pointers, root `CONTEXT.md`, a `CONTEXT.md` per working folder, `setup/questionnaire.md` if the factory is configured per user.
6. Walk test (see "Walk test").

## Restructure mode

1. Inventory read-only: what each area is, last touched, what refers to it.
2. Find the hidden form: the mess usually holds a real pipeline, library or map that grew without a skeleton. Extract it.
3. Classify every file: Catalog / Contract / Factory / Product / Dead (Dead goes to `_archive/`, never deleted).
4. Find every referrer before proposing a move: links, `../` paths, symlinks, and outside consumers (other repos, CI, cron, agent configs). Outside consumers come from the owner, not a disk crawl. A file with a live referrer stays, or moves with every referrer updated in the same change.
5. Approval gate: target tree plus a migration table: Old path | New path | Role | Referrers | Case-collision warning. Wait for sign-off.
6. Migrate: confirm git or a backup first; check case-folded collisions (on macOS/Windows a rename to `CONTEXT.md` silently overwrites `context.md`); copy, verify count and hashes (zipped office files: compare unzipped content), update referrers, dedupe to one home, keep the blank template apart from the filled deployment, then remove originals.
7. Walk test, plus: every pre-existing reference still resolves (`python3 -I _tools/links.py`).

## Walk test (cold agent, no memory)

- Root: *where am I* and *where do I go for task X* within `AGENTS.md` plus at most two reads.
- Any working folder: contract names exact inputs, the one job, outputs, the check.
- Status stated purely from disk, `check.md` verdicts included (`/icm-status`).
- No routing file carries content; no fact lives in two places.
- `links.py` passes.
- One contract plus its inputs stays under ~8,000 tokens (`icm_budget.py`).
- Every broken invariant is explained where it breaks.
- The form's own checks (System map: answer "what is X" and "what moves if X changes" from the map entry plus one card).

## Where ICM loses

Real-time multi-agent collaboration, high-concurrency multi-user serving, and automated branching on mid-pipeline model decisions need framework code (LangGraph, AutoGen and the like). Error recovery in ICM is manual: edit the output, re-run the stage. Branching is a person's choice between `03a_` and `03b_`. It fits sequential, checked, repeatable work.

## How strong the evidence is

The paper's evidence is practitioner reports, not a benchmark: an invite-only community of 52 members, self-reported and informal; 30 of the 33 who ran multi-stage workspaces reported a U-shaped editing pattern (heavy edits at the first and last stages, light in the middle); all testing used one model family (Claude Opus 4.6 / Sonnet 4.6); no controlled comparison against a monolithic prompt. The structural arguments (lost-in-the-middle degradation, tool-definition bloat) are well sourced; the claim that ICM beats alternatives on quality is untested.
