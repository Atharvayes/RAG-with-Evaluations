from deepeval.test_case import LLMTestCase

from evaluation.test_cases import TEST_DATASET


def build_test_cases(rag_function):

    test_cases = []
    execution_metadata = []

    for item in TEST_DATASET:

        print(f"\nRunning RAG: {item['id']}")

        result = rag_function(item["question"])

        answer = result["answer"]

        citations = result.get("citations", [])

        retrieved_context = result.get(
            "retrieved_context", []
        )

        # Include citations in the actual output.
        actual_output = (
            f"{answer}\n\n"
            f"Citations: {citations}"
        )

        test_case = LLMTestCase(

            input=item["question"],

            actual_output=actual_output,

            expected_output=item["expected_answer"],

            retrieval_context=retrieved_context

        )

        test_cases.append(test_case)

        execution_metadata.append({

            "id": item["id"],

            "category": item["category"],

            "answer": answer,

            "expected_sources": item["expected_sources"],

            "citations": citations,

            "latency": result.get("latency"),

            "retrieved_chunks": result.get(
                "retrieved_chunks", []
            ),

            "selected_chunks": result.get(
                "selected_chunks", []
            ),

            "context_tokens": result.get(
                "context_tokens", 0
            )

        })

    return test_cases, execution_metadata