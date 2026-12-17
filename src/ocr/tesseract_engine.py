
from pathlib import Path

import pytesseract
from PIL import Image, UnidentifiedImageError
from pytesseract import Output

from src.ocr.base import BaseOCREngine
from src.ocr.ocr_result import OCRResult, OCRWord


class TesseractEngine(BaseOCREngine):
    """
    Tesseract OCR adapter for printed text recognition.
    """

    def __init__(
        self,
        tesseract_path: str = r"D:\Tesseract_OCR\tesseract.exe",
        language: str = "eng"
    ):
        self.tesseract_path = tesseract_path
        self.language = language

        # Configure pytesseract to use the installed executable.
        pytesseract.pytesseract.tesseract_cmd = tesseract_path

    @property
    def engine_name(self) -> str:
        return "tesseract"

    @property
    def engine_version(self) -> str | None:
        try:
            version = str(pytesseract.get_tesseract_version())
            return version.splitlines()[0].strip()
        except (pytesseract.TesseractNotFoundError, OSError):
            return None

    def is_available(self) -> bool:
        try:
            pytesseract.get_tesseract_version()
            return True
        except (pytesseract.TesseractNotFoundError, OSError):
            return False

    def recognize(self, image_path: str | Path) -> OCRResult:
        """
        Recognize printed text from an image.

        Returns text, word confidence, and bounding boxes.
        """

        image_path = Path(image_path)

        if not image_path.exists():
            return self._failed_result(
                "Image file does not exist."
            )

        if not image_path.is_file():
            return self._failed_result(
                "The supplied path is not a file."
            )

        if not self.is_available():
            return self._failed_result(
                "Tesseract OCR is not available."
            )

        try:
            with Image.open(image_path) as image:
                image.load()

                recognized_text = pytesseract.image_to_string(
                    image,
                    lang=self.language
                )

                data = pytesseract.image_to_data(
                    image,
                    lang=self.language,
                    output_type=Output.DICT
                )

            words = []

            for index, word_text in enumerate(data["text"]):
                word_text = word_text.strip()

                if not word_text:
                    continue

                try:
                    confidence = float(data["conf"][index])
                except (ValueError, TypeError):
                    confidence = -1

                # Tesseract uses negative confidence values
                # for non-word entries.
                if confidence < 0:
                    continue

                bounding_box = (
                    int(data["left"][index]),
                    int(data["top"][index]),
                    int(data["width"][index]),
                    int(data["height"][index])
                )

                words.append(
                    OCRWord(
                        text=word_text,
                        confidence=confidence,
                        bounding_box=bounding_box
                    )
                )

            valid_confidences = [
                word.confidence
                for word in words
                if word.confidence is not None
            ]

            average_confidence = (
                sum(valid_confidences) / len(valid_confidences)
                if valid_confidences else None
            )

            if not recognized_text.strip():
                return OCRResult(
                    status="failed",
                    text="",
                    engine_name=self.engine_name,
                    engine_version=self.engine_version,
                    errors=["No text was recognized."]
                )

            return OCRResult(
                status="success",
                text=recognized_text.strip(),
                engine_name=self.engine_name,
                engine_version=self.engine_version,
                confidence=average_confidence,
                words=words
            )

        except (
            UnidentifiedImageError,
            OSError,
            pytesseract.TesseractNotFoundError,
            pytesseract.TesseractError
        ) as error:
            return self._failed_result(str(error))

    def _failed_result(self, error_message: str) -> OCRResult:
        return OCRResult(
            status="failed",
            text="",
            engine_name=self.engine_name,
            engine_version=self.engine_version,
            errors=[error_message]
        )
