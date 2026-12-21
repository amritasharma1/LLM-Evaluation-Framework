"""Model adapters. The demo adapter is deterministic and needs no credentials."""
from abc import ABC, abstractmethod

class BaseAdapter(ABC):
    @abstractmethod
    def generate(self, question: str, context: str) -> dict:
        """Return {'answer': str, optional 'input_tokens': int, 'output_tokens': int}."""
        raise NotImplementedError

class DemoAdapter(BaseAdapter):
    """A transparent demo adapter that returns the supplied context as a concise answer."""
    def generate(self, question: str, context: str) -> dict:
        answer = context.strip() or "I don't have enough context to answer that."
        return {"answer": answer, "input_tokens": None, "output_tokens": None}
