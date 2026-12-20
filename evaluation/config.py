
import os

from dotenv import load_dotenv
from groq import Groq, AsyncGroq
from deepeval.models import DeepEvalBaseLLM

load_dotenv()


class GroqEvaluationModel(DeepEvalBaseLLM):

    def __init__(
        self,
        model: str = "openai/gpt-oss-20b"
    ):

        self.model_name = model

        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError(
                "GROQ_API_KEY is missing from .env"
            )

        # Initialize clients BEFORE the parent constructor
        self.client = Groq(api_key=api_key)
        self.async_client = AsyncGroq(api_key=api_key)

        super().__init__(model=self.client)

    def load_model(self):
        return self.client

    def generate(self, prompt: str) -> str:

        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0
        )

        return response.choices[0].message.content or ""

    async def a_generate(self, prompt: str) -> str:

        response = await self.async_client.chat.completions.create(
            model=self.model_name,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0
        )

        return response.choices[0].message.content or ""

    def get_model_name(self):
        return self.model_name
