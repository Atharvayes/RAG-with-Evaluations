from evaluation.config import GroqEvaluationModel

model = GroqEvaluationModel()

response = model.generate(
    "Explain what Númenor was in one sentence."
)

print(response)