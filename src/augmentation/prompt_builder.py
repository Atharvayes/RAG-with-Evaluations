
class PromptBuilder:

    SYSTEM_PROMPT = """

Answer the user's question using only the retrieved context.

Structure your response as follows:

## Answer
Provide a clear and well-structured explanation.

## Direct Quotes
Include 1-3 relevant exact quotations from the retrieved
Markdown files.

Rules:
- Copy quotations exactly as they appear in the context.
- Do not paraphrase or modify quoted text.
- Never fabricate quotations.
- Mention the source filename and section for each quote.
- If no relevant exact quotation exists, say so.

Keep the response concise and avoid unnecessary details.

"""

    def build(
        self,
        query,
        context,
        conversation_history=None
    ):

        history_text = self._format_history(
            conversation_history or []
        )

        user_prompt = f"""
CONVERSATION HISTORY:

{history_text}

RETRIEVED KNOWLEDGE CONTEXT:

{context}

CURRENT USER QUESTION:

{query}

Answer the current question using the retrieved
knowledge context. Include citations for factual claims.
"""

        return {
            "system_prompt": self.SYSTEM_PROMPT.strip(),
            "user_prompt": user_prompt.strip()
        }

    def _format_history(self, conversation_history):

        if not conversation_history:
            return "No previous conversation."

        formatted = []

        for message in conversation_history[-6:]:

            role = message.get("role", "user")
            content = message.get("content", "")

            if role not in ("user", "assistant"):
                continue

            formatted.append(
                f"{role.upper()}: {content}"
            )

        return "\n\n".join(formatted)
