from __future__ import annotations
from abc import ABC, abstractmethod
from src.smart_triage.domain.triage_result import TriageOutput

class TextProcessor(ABC):
    """
    Interface for text processing components.
    """

    @abstractmethod
    def process(self, triage: TriageOutput) -> TriageOutput:
        """
        Abstract method to process text data within a TriageOutput.
        """
        pass