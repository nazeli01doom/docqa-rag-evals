from evals.run_evals import run


def test_eval_suite_meets_quality_bar():
    r = run(k=3, use_llm=False)
    assert r["overall"] >= 0.85, r["rows"]
