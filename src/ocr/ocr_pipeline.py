
from pathlib import Path

from src.ocr.base import BaseOCREngine
from src.ocr.ocr_result import OCRResult


class OCRPipeline:
    """
    Coordinates OCR recognition using a selected OCR engine.
    """

    def __init__(self, engine: BaseOCREngine):
        self.engine = engine

    def process(self, image_path: str | Path) -> OCRResult:
        """
        Process an image using the configured OCR engine.
        """

        try:
            if not self.engine.is_available():
                return self._failed_result(
                    "OCR engine is not available."
                )

            result = self.engine.recognize(image_path)

            if not isinstance(result, OCRResult):
                return self._failed_result(
                    "OCR engine returned an invalid result."
                )

            return result

        except Exception as error:
            return self._failed_result(
                f"Unexpected OCR pipeline error: {error}"
            )

    def _failed_result(self, error_message: str) -> OCRResult:
        return OCRResult(
            status="failed",
            text="",
            engine_name=self.engine.engine_name,
            engine_version=None,
            errors=[error_message]
        )
