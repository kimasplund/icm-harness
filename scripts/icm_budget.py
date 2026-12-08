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
