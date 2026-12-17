
from dataclasses import dataclass, field


@dataclass
class OCRWord:
    """
    Represents one recognized word.

    Confidence is a percentage between 0 and 100.
    Bounding box format: (left, top, width, height).
    """

    text: str
    confidence: float | None = None
    bounding_box: tuple[int, int, int, int] | None = None

    def to_dict(self) -> dict:
        return {
            "text": self.text,
            "confidence": self.confidence,
            "bounding_box": self.bounding_box
        }


@dataclass
class OCRResult:
    """
    Standardized output returned by every OCR engine.
    """

    status: str
    text: str
    engine_name: str
    engine_version: str | None = None

    confidence: float | None = None
    words: list[OCRWord] = field(default_factory=list)

    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def __post_init__(self):
        if self.status not in {"success", "partial", "failed"}:
            raise ValueError("Invalid OCR result status.")

        if not self.engine_name.strip():
            raise ValueError("Engine name cannot be empty.")

        if self.confidence is not None:
            if not 0 <= self.confidence <= 100:
                raise ValueError(
                    "Confidence must be between 0 and 100."
                )

        if self.status == "failed" and not self.errors:
            raise ValueError(
                "Failed OCR results must contain an error."
            )

    def to_dict(self) -> dict:
        """
        Convert the OCR result into a JSON-friendly dictionary.
        """

        return {
            "status": self.status,
            "text": self.text,
            "confidence": self.confidence,
            "words": [
                word.to_dict() for word in self.words
            ],
            "engine": {
                "name": self.engine_name,
                "version": self.engine_version
            },
            "errors": self.errors.copy(),
            "warnings": self.warnings.copy()
        }
