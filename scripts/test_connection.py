
from src.generation.llm_client import GroqLLMClient


def main():

    llm = GroqLLMClient()

    print("Testing Groq connection...")

    result = llm.generate(
        system_prompt="You are a helpful assistant.",
        user_prompt="Explain what Middle-earth is in two sentences.",
        temperature=0.2,
        max_tokens=200
    )

    print("\n========== MODEL RESPONSE ==========")
    print(result["answer"])

    print("\n========== MODEL ==========")
    print(result["model"])

    print("\n========== TOKEN USAGE ==========")
    print(result["usage"])


if __name__ == "__main__":
    main()
