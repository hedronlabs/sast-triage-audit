"""Reproduce the pairwise agreement matrix from the multi-judge SAST-triage audit.

Reads data/four_judge_merged.json (one row per case, verdicts from six judges)
and prints:
  1. the pairwise agreement matrix across all judges, and
  2. each judge's agreement with the SastBench-shipped label.

These are the numbers quoted in the README. No external dependencies.

Usage:
    python scripts/analyze.py
"""
from __future__ import annotations

import json
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "four_judge_merged.json"

# Display names. "ours" = the Hedron Labs on-prem specialist.
JUDGES = {
    "sb": "SastBench",
    "sonnet": "Sonnet 4.5",
    "gemini": "Gemini 2.5 Pro",
    "ours": "Hedron 7B",
    "human": "Human",
    "gpt53": "GPT-5.3-codex",
}


def main() -> None:
    rows = json.loads(DATA.read_text(encoding="utf-8"))
    keys = list(JUDGES)
    # Keep only cases where every judge produced a TP/FP verdict.
    full = [r for r in rows if all(r.get(k) in ("TP", "FP") for k in keys)]
    print(f"cases with all {len(keys)} verdicts: {len(full)}\n")

    # 1. Pairwise agreement matrix.
    print("pairwise agreement (%)")
    head = "".join(f"{JUDGES[k][:9]:>11s}" for k in keys)
    print(f"{'':>14s}{head}")
    for a in keys:
        cells = []
        for b in keys:
            if a == b:
                cells.append(f"{'-':>11s}")
                continue
            agree = sum(1 for r in full if r[a] == r[b]) / len(full) * 100
            cells.append(f"{agree:>10.1f}%")
        print(f"{JUDGES[a]:>14s}{''.join(cells)}")

    # 2. Agreement with the shipped SastBench label, sorted.
    print("\nagreement with SastBench label")
    scored = []
    for k in keys:
        if k == "sb":
            continue
        agree = sum(1 for r in full if r[k] == r["sb"]) / len(full) * 100
        scored.append((agree, JUDGES[k]))
    for agree, name in sorted(scored, reverse=True):
        print(f"  {name:>16s}: {agree:5.1f}%")

    spread = max(s for s, _ in scored) - min(s for s, _ in scored)
    print(f"\nspread across evaluators: {spread:.1f} points")


if __name__ == "__main__":
    main()
