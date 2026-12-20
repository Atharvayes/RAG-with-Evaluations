import json

from pathlib import Path
from datetime import datetime, timezone
from statistics import mean

from evaluation.dataset import build_test_cases
from evaluation.evaluation_metrics import ALL_METRICS


RESULTS_DIR = Path(__file__).parent / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)


def evaluate_rag(rag_function):

    print("\nStarting RAG Evaluation...\n")

    test_cases, metadata = build_test_cases(rag_function)

    results = []

    for index, test_case in enumerate(test_cases):

        test_metadata = metadata[index]

        print(f"\nEvaluating: {test_metadata['id']}")

        metric_results = {}

        for metric in ALL_METRICS:

            metric_name = getattr(
                metric,
                "name",
                metric.__class__.__name__
                )

            try:

                metric.measure(test_case)

                metric_results[metric_name] = {
                    "score": metric.score,
                    "threshold": metric.threshold,
                    "success": metric.is_successful(),
                    "reason": metric.reason
                }

                print(
                    f"{metric_name}: {metric.score:.3f}"
                )

            except Exception as error:

                metric_results[metric_name] = {
                    "score": None,
                    "threshold": getattr(metric, "threshold", None),
                    "success": False,
                    "reason": str(error)
                }

                print(f"{metric_name} FAILED: {error}")

        results.append({

            "id": test_metadata["id"],
            "category": test_metadata["category"],
            "question": test_case.input,
            "actual_answer": test_metadata["answer"],
            "expected_answer": test_case.expected_output,
            "expected_sources": test_metadata["expected_sources"],
            "citations": test_metadata["citations"],
            "latency": test_metadata["latency"],
            "metrics": metric_results

        })

    return save_results(results)


def save_results(results):

    timestamp = datetime.now(
        timezone.utc
    ).strftime("%Y%m%d_%H%M%S")

    metric_names = set()

    for result in results:
        metric_names.update(result["metrics"].keys())

    aggregate = {}

    for name in sorted(metric_names):

        scores = [
            result["metrics"][name]["score"]
            for result in results
            if result["metrics"][name]["score"] is not None
        ]

        passed = sum(
            1
            for result in results
            if result["metrics"][name]["success"]
        )

        aggregate[name] = {
            "average_score": (
                round(mean(scores), 4) if scores else None
            ),
            "passed": passed,
            "failed": len(scores) - passed,
            "evaluated": len(scores)
        }

    report = {
        "timestamp": timestamp,
        "total_test_cases": len(results),
        "aggregate_metrics": aggregate,
        "results": results
    }

    output_file = (
        RESULTS_DIR / f"evaluation_{timestamp}.json"
    )

    with open(output_file, "w", encoding="utf-8") as file:

        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nEvaluation completed.")
    print(json.dumps(aggregate, indent=4))
    print(f"\nReport saved: {output_file}")

    return report