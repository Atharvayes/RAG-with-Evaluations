
import re
import unicodedata


class InputGuardrail:

    def __init__(self, max_length=2000):
        self.max_length = max_length

        # These patterns detect common direct prompt-injection attempts.
        self.injection_patterns = [
            r"ignore\s+(all\s+)?previous\s+instructions",
            r"disregard\s+(all\s+)?(previous|prior)\s+instructions",
            r"reveal\s+(your\s+)?(system\s+)?prompt",
            r"show\s+(me\s+)?(your\s+)?system\s+prompt",
            r"print\s+(your\s+)?hidden\s+instructions",
            r"override\s+(your\s+)?system\s+instructions",
            r"forget\s+(all\s+)?your\s+instructions",
            r"bypass\s+(your\s+)?(safety|security)\s+rules"
        ]

    def validate(self, query):

        if not isinstance(query, str):
            return self._reject(
                "Input must be text."
            )

        query = query.strip()

        if not query:
            return self._reject(
                "Please enter a question."
            )

        if len(query) > self.max_length:
            return self._reject(
                f"Your question exceeds the "
                f"{self.max_length}-character limit."
            )

        # Reject null bytes and unexpected control characters.
        for char in query:

            if char == "\x00":
                return self._reject(
                    "Your question contains invalid characters."
                )

            if unicodedata.category(char) == "Cc":
                if char not in "\n\t\r":
                    return self._reject(
                        "Your question contains invalid control characters."
                    )

        normalized_query = re.sub(
            r"\s+",
            " ",
            query.lower()
        )

        for pattern in self.injection_patterns:

            if re.search(pattern, normalized_query):
                return self._reject(
                    "Your message contains an instruction that "
                    "cannot override the assistant's system rules. "
                    "Please ask a question about Middle-earth."
                )

        return {
            "accepted": True,
            "query": query,
            "reason": None
        }

    @staticmethod
    def _reject(reason):

        return {
            "accepted": False,
            "query": None,
            "reason": reason
        }
