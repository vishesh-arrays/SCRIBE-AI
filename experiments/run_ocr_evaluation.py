
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ocr.tesseract_engine import TesseractEngine
from src.ocr.ocr_pipeline import OCRPipeline
from src.evaluation.ocr_metrics import evaluate_ocr


FONT_PATH = Path(r"C:\Windows\Fonts\arial.ttf")

TEST_CASES = [
    {
        "name": "Small printed text",
        "font_size": 26,
        "text": "SCRIBE AI is learning optical character recognition."
    },
    {
        "name": "Medium printed text",
        "font_size": 38,
        "text": "The quick brown fox jumps over 13 lazy dogs."
    },
    {
        "name": "Multi-line text",
        "font_size": 32,
        "text": (
            "Document intelligence starts with reliable text.\n"
            "OCR converts printed images into machine-readable words.\n"
            "SCRIBE AI evaluates recognition quality."
        )
    }
]


def create_test_image(text, font_size, image_path):
    """Generate a clean printed-text image."""

    font = ImageFont.truetype(str(FONT_PATH), font_size)

    temporary_image = Image.new("RGB", (10, 10), "white")
    draw = ImageDraw.Draw(temporary_image)

    spacing = 15

    bounding_box = draw.multiline_textbbox(
        (0, 0),
        text,
        font=font,
        spacing=spacing
    )

    padding = 50

    width = bounding_box[2] - bounding_box[0] + padding * 2
    height = bounding_box[3] - bounding_box[1] + padding * 2

    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)

    draw.multiline_text(
        (
            padding - bounding_box[0],
            padding - bounding_box[1]
        ),
        text,
        fill="black",
        font=font,
        spacing=spacing
    )

    image.save(image_path)


def normalize_whitespace(text):
    """Normalize layout whitespace without changing words or punctuation."""

    return " ".join(text.split())


def main():

    print("=" * 65)
    print("SCRIBE AI - OCR EVALUATION EXPERIMENT")
    print("=" * 65)

    if not FONT_PATH.exists():
        raise FileNotFoundError(f"Font not found: {FONT_PATH}")

    engine = TesseractEngine()
    pipeline = OCRPipeline(engine)

    if not engine.is_available():
        print("ERROR: Tesseract is unavailable.")
        return

    print("Engine:", engine.engine_name)
    print("Version:", engine.engine_version)

    all_cer = []
    all_wer = []

    with TemporaryDirectory() as directory:

        for index, case in enumerate(TEST_CASES, start=1):

            image_path = Path(directory) / f"sample_{index}.png"

            create_test_image(
                case["text"],
                case["font_size"],
                image_path
            )

            result = pipeline.process(image_path)

            reference = normalize_whitespace(case["text"])
            recognized = normalize_whitespace(result.text)

            metrics = evaluate_ocr(reference, recognized)

            cer = metrics["cer"]
            wer = metrics["wer"]

            all_cer.append(cer)
            all_wer.append(wer)

            print("\n" + "-" * 65)
            print(f"TEST {index}: {case['name']}")
            print("-" * 65)

            print("Status:", result.status)
            print("Font size:", case["font_size"])
            print("Confidence:", result.confidence)

            print("\nExpected:")
            print(reference)

            print("\nRecognized:")
            print(recognized)

            print("\nCER:", f"{cer * 100:.2f}%")
            print("WER:", f"{wer * 100:.2f}%")

            print("Errors:", result.errors)

    print("\n" + "=" * 65)
    print("OVERALL RESULTS")
    print("=" * 65)

    print(
        "Average CER:",
        f"{sum(all_cer) / len(all_cer) * 100:.2f}%"
    )

    print(
        "Average WER:",
        f"{sum(all_wer) / len(all_wer) * 100:.2f}%"
    )

    print("\nEvaluation completed.")


if __name__ == "__main__":
    main()
