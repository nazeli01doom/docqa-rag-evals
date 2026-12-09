"""Evaluate retrieval and answer quality on evals/dataset.json.

Metrics
  hit@k        : correct source file is among the top-k retrieved chunks
  facts        : answer contains every required keyword (case-insensitive)
  abstain      : for out-of-scope questions, the system says it does not know

Usage:  python -m evals.run_evals [--k 3] [--llm] [--min-score 0.85]
Exits with code 1 when the overall score is below --min-score (used in CI).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from docqa import DocQA
from docqa.generation import NO_ANSWER


def run(k: int = 3, use_llm: bool = False, dataset: Path | None = None) -> dict:
    path = dataset or Path(__file__).with_name("dataset.json")
    cases = json.loads(path.read_text(encoding="utf-8"))
    qa = DocQA()
    rows, hit, facts, abstain = [], [], [], []
    for c in cases:
        res = qa.ask(c["q"], k=k, use_llm=use_llm)
        sources = [s.source for s in res.sources]
        if c["source"] is None:  # out-of-scope question: must abstain
            ok = res.answer.strip() == NO_ANSWER
            abstain.append(ok)
            rows.append((c["q"], "abstain", ok))
            continue
        h = c["source"] in sources
        f = all(w.lower() in res.answer.lower() for w in c["must_contain"])
        hit.append(h)
        facts.append(f)
        rows.append((c["q"], f"hit={h} facts={f}", h and f))
    mean = lambda xs: sum(xs) / len(xs) if xs else 0.0
    overall = mean([r[2] for r in rows])
    return {"hit_at_k": mean(hit), "facts": mean(facts), "abstain": mean(abstain),
            "overall": overall, "rows": rows, "n": len(rows)}


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--k", type=int, default=3)
    p.add_argument("--llm", action="store_true", help="use the Claude generator (needs ANTHROPIC_API_KEY)")
    p.add_argument("--min-score", type=float, default=0.85)
    a = p.parse_args()
    r = run(a.k, a.llm)
    for q, detail, ok in r["rows"]:
        print(f"{'PASS' if ok else 'FAIL'}  {q}  [{detail}]")
    print(f"\ncases={r['n']}  hit@{a.k}={r['hit_at_k']:.2f}  facts={r['facts']:.2f}  "
          f"abstain={r['abstain']:.2f}  overall={r['overall']:.2f}")
    return 0 if r["overall"] >= a.min_score else 1


if __name__ == "__main__":
    sys.exit(main())
