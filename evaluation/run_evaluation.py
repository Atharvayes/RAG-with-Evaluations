
from evaluation.rag_adapter import RAGEvaluationAdapter
from evaluation.evaluator import evaluate_rag
from evaluation.dataset import build_test_cases
from evaluation.evaluation_metrics import ALL_METRICS

def main():

    print("\n===================================")
    print("   MIDDLE-EARTH RAG EVALUATION")
    print("===================================\n")

    # Initialize RAG pipeline once
    adapter = RAGEvaluationAdapter()

    # Pass adapter.query as the RAG function
    report = evaluate_rag(
        rag_function=adapter.query
    )

    print("\n===================================")
    print("       EVALUATION SUMMARY")
    print("===================================\n")

    print("Total test cases:", report["total_test_cases"])

    print("\nEvaluation finished successfully.")


if __name__ == "__main__":
    main()
