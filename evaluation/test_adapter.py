from evaluation.rag_adapter import RAGEvaluationAdapter

adapter = RAGEvaluationAdapter()

result = adapter.query(
    "Who was Gandalf?"
)

print("\nANSWER:")
print(result["answer"])

print("\nRETRIEVED CHUNKS:")
print(len(result["retrieved_chunks"]))

print("\nSELECTED CHUNKS:")
print(len(result["selected_chunks"]))

print("\nCITATIONS:")
print(result["citations"])

print("\nLATENCY:")
print(result["latency"])

print("\nCONTEXT TOKENS:")
print(result["context_tokens"])