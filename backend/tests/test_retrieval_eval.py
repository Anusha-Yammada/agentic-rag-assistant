from evaluation.run_eval import evaluate


def test_retrieval_does_not_regress():
    result = evaluate()
    assert result["recall_at_3"] >= 0.9, result["misses"]
