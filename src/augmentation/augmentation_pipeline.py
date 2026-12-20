
from src.augmentation.context_assembler import ContextAssembler
from src.augmentation.prompt_builder import PromptBuilder


class AugmentationPipeline:

    def __init__(self, max_context_tokens=5000):

        self.context_assembler = ContextAssembler(
            max_context_tokens=max_context_tokens
        )

        self.prompt_builder = PromptBuilder()

    def augment(
        self,
        query,
        retrieved_chunks,
        conversation_history=None
    ):

        # Step 1: Select and assemble relevant context.
        assembled = self.context_assembler.assemble(
            retrieved_chunks
        )

        # Step 2: Build the prompts.
        prompts = self.prompt_builder.build(
            query=query,
            context=assembled["context"],
            conversation_history=conversation_history
        )

        return {
            "query": query,
            "system_prompt": prompts["system_prompt"],
            "user_prompt": prompts["user_prompt"],
            "context": assembled["context"],
            "citations": assembled["citations"],
            "selected_chunks": assembled["selected_chunks"],
            "context_tokens": assembled["context_tokens"]
        }
