
from abc import ABC, abstractmethod
from pathlib import Path

from src.ocr.ocr_result import OCRResult


class BaseOCREngine(ABC):
    """
    Common interface for all OCR engines.

    Every OCR engine must provide its name, version,
    availability check, and text recognition method.
    """

    @property
    @abstractmethod
    def engine_name(self) -> str:
        """Return the OCR engine name."""
        pass

    @property
    @abstractmethod
    def engine_version(self) -> str | None:
        """Return the OCR engine version."""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Check whether the OCR engine is available."""
        pass

    @abstractmethod
    def recognize(self, image_path: str | Path) -> OCRResult:
        """
        Recognize text from an image.

        Returns a standardized OCRResult.
        """
        pass
