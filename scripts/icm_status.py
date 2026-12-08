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
