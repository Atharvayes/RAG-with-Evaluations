
from deepeval.metrics import (
    AnswerRelevancyMetric,
    FaithfulnessMetric,
    ContextualRelevancyMetric,
    GEval
)

from deepeval.test_case import LLMTestCaseParams

from evaluation.config import GroqEvaluationModel


evaluation_model = GroqEvaluationModel()


# 1. Answer Relevancy
answer_relevancy = AnswerRelevancyMetric(
    threshold=0.7,
    model=evaluation_model,
    include_reason=True
)


# 2. Faithfulness
faithfulness = FaithfulnessMetric(
    threshold=0.7,
    model=evaluation_model,
    include_reason=True
)


# 3. Contextual Relevancy
contextual_relevancy = ContextualRelevancyMetric(
    threshold=0.7,
    model=evaluation_model,
    include_reason=True
)


# 4. Answer Correctness
answer_correctness = GEval(
    name="Answer Correctness",

    criteria=(
        "Evaluate whether the actual answer is factually "
        "correct compared with the expected answer. "
        "Penalize fabricated information, factual errors, "
        "and missing important information."
    ),

    evaluation_params=[
        LLMTestCaseParams.INPUT,
        LLMTestCaseParams.ACTUAL_OUTPUT,
        LLMTestCaseParams.EXPECTED_OUTPUT
    ],

    threshold=0.7,
    model=evaluation_model
)


# 5. Citation Relevancy
citation_relevancy = GEval(
    name="Citation Relevancy",

    criteria=(
        "Evaluate whether the citations provided in the "
        "actual answer correctly identify the source "
        "documents supporting the answer. Penalize "
        "irrelevant, missing, or unsupported citations."
    ),

    evaluation_params=[
        LLMTestCaseParams.INPUT,
        LLMTestCaseParams.ACTUAL_OUTPUT,
        LLMTestCaseParams.RETRIEVAL_CONTEXT
    ],

    threshold=0.7,
    model=evaluation_model
)


ALL_METRICS = [
    answer_relevancy,
    faithfulness,
    contextual_relevancy,
    answer_correctness,
    citation_relevancy
]
