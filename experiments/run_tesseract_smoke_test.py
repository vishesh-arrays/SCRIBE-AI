
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ocr.tesseract_engine import TesseractEngine
from src.ocr.ocr_pipeline import OCRPipeline


EXPECTED_TEXT = (
    "SCRIBE AI OCR TEST\n"
    "The quick brown fox jumps over 13 lazy dogs."
)


def create_test_image(image_path: Path):
    """Generate a controlled printed-text test image."""

    image = Image.new("RGB", (1500, 400), "white")
    draw = ImageDraw.Draw(image)

    font_path = Path(r"C:\Windows\Fonts\arial.ttf")

    if not font_path.exists():
        raise FileNotFoundError(
            f"Arial font not found: {font_path}"
        )

    font = ImageFont.truetype(str(font_path), 55)

    draw.text(
        (70, 80),
        "SCRIBE AI OCR TEST",
        fill="black",
        font=font
    )

    draw.text(
        (70, 190),
        "The quick brown fox jumps over 13 lazy dogs.",
        fill="black",
        font=font
    )

    image.save(image_path)


def main():

    print("=" * 55)
    print("SCRIBE AI - TESSERACT REAL OCR TEST")
    print("=" * 55)

    engine = TesseractEngine()
    pipeline = OCRPipeline(engine)

    print("\nEngine:", engine.engine_name)
    print("Version:", engine.engine_version)
    print("Available:", engine.is_available())

    if not engine.is_available():
        print("\nERROR: Tesseract is unavailable.")
        return

    with TemporaryDirectory() as directory:

        image_path = Path(directory) / "ocr_test.png"

        create_test_image(image_path)

        print("\nGenerated test image successfully.")

        result = pipeline.process(image_path)

        print("\n--- OCR RESULT ---")
        print("Status:", result.status)
        print("Engine:", result.engine_name)
        print("Confidence:", result.confidence)

        print("\nRecognized text:")
        print("-" * 40)
        print(result.text)
        print("-" * 40)

        print("\nRecognized words:", len(result.words))

        print("\nWord-level details:")

        for word in result.words:
            print(
                f"Text: {word.text:<15} "
                f"Confidence: {word.confidence!s:<8} "
                f"Box: {word.bounding_box}"
            )

        print("\nErrors:", result.errors)
        print("Warnings:", result.warnings)

        normalized_expected = " ".join(EXPECTED_TEXT.split())
        normalized_actual = " ".join(result.text.split())

        print("\n--- BASIC COMPARISON ---")
        print("Expected:", normalized_expected)
        print("Actual:  ", normalized_actual)
        print(
            "Exact match:",
            normalized_expected == normalized_actual
        )

    print("\nTest completed.")


if __name__ == "__main__":
    main()
