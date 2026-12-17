
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


# --------------------------------------------------
# 1. PROJECT PATHS AND CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_DIR = (
    PROJECT_ROOT
    / "experiments"
    / "datasets"
    / "ocr_benchmark_v1"
)

IMAGE_DIR = (
    PROJECT_ROOT
    / "data"
    / "experiments"
    / "ocr_benchmark_v1"
    / "images"
)

MANIFEST_PATH = DATASET_DIR / "manifest.json"

FONT_PATH = Path(r"C:\Windows\Fonts\arial.ttf")

IMAGE_WIDTH = 1800
MARGIN = 60
BACKGROUND = "white"
TEXT_COLOR = "black"


# --------------------------------------------------
# 2. BENCHMARK SAMPLE DEFINITIONS
# --------------------------------------------------

SAMPLES = [
    # Small printed text: 5 samples
    {
        "category": "small_printed",
        "font_size": 20,
        "text": [
            "Optical character recognition converts printed text into digital information.",
            "SCRIBE AI is designed to process documents and extract readable content.",
            "Accurate text recognition is important for reliable document analysis.",
            "A computer can identify letters, numbers, and punctuation in an image.",
            "The quality of an image can influence the final recognition result."
        ]
    },

    # Medium printed text: 5 samples
    {
        "category": "medium_printed",
        "font_size": 28,
        "text": [
            "Document processing begins with file detection and validation.",
            "Image preprocessing can improve the quality of scanned documents.",
            "OCR engines return text and may also provide confidence scores.",
            "A benchmark helps compare different recognition systems fairly.",
            "Every experiment should record its settings and results."
        ]
    },

    # Large printed text: 5 samples
    {
        "category": "large_printed",
        "font_size": 42,
        "text": [
            "SCRIBE AI",
            "DOCUMENT INTELLIGENCE",
            "TEXT RECOGNITION",
            "ACCURACY MATTERS",
            "BENCHMARK VERSION ONE"
        ]
    },

    # Multi-line paragraphs: 5 samples
    {
        "category": "multiline_paragraph",
        "font_size": 28,
        "text": [
            "Optical character recognition is an important part of document intelligence. It allows computers to convert text inside images into machine-readable information.",

            "A document processing system may receive PDFs, scanned pages, and photographs. Each input can have different quality issues that affect recognition.",

            "A reliable OCR pipeline should preserve the original document. It should also record processing errors instead of silently ignoring failed pages.",

            "Benchmark datasets use reference text to measure recognition quality. The same samples should be used when comparing different OCR engines.",

            "Character error rate and word error rate help describe recognition mistakes. However, benchmark results must always be interpreted in context."
        ]
    },

    # Numbers and punctuation: 5 samples
    {
        "category": "numbers_punctuation",
        "font_size": 30,
        "text": [
            "Invoice No: 2026-1048 | Total: Rs. 12,450.75",
            "Date: 17/12/2026; Time: 11:30 AM.",
            "Email: test.user@example.com",
            "Order #5821: 3 items, 2.5 kg, 100% verified.",
            "Values: 1234567890, 98.76, (45), +91-98765-43210"
        ]
    }
]


# --------------------------------------------------
# 3. TEXT WRAPPING
# --------------------------------------------------

def wrap_text(text, font, draw, max_width):
    """
    Wrap text so that it fits inside the image.

    Returns a list of lines.
    """

    wrapped_lines = []

    for paragraph in text.split("\n"):
        words = paragraph.split()

        if not words:
            wrapped_lines.append("")
            continue

        current_line = ""

        for word in words:
            candidate = (
                word if not current_line
                else current_line + " " + word
            )

            if draw.textlength(candidate, font=font) <= max_width:
                current_line = candidate
            else:
                if current_line:
                    wrapped_lines.append(current_line)

                current_line = word

        if current_line:
            wrapped_lines.append(current_line)

    return wrapped_lines


# --------------------------------------------------
# 4. IMAGE GENERATION
# --------------------------------------------------

def generate_image(text, font_size, output_path):
    """
    Generate one clean text image.

    Returns the final rendered text and image dimensions.
    """

    font = ImageFont.truetype(str(FONT_PATH), font_size)

    # Temporary image used for measuring text.
    temporary_image = Image.new("RGB", (IMAGE_WIDTH, 100), BACKGROUND)
    draw = ImageDraw.Draw(temporary_image)

    max_text_width = IMAGE_WIDTH - (2 * MARGIN)

    lines = wrap_text(
        text,
        font,
        draw,
        max_text_width
    )

    line_spacing = int(font_size * 1.6)

    image_height = (
        (2 * MARGIN)
        + (len(lines) * line_spacing)
    )

    image = Image.new(
        "RGB",
        (IMAGE_WIDTH, image_height),
        BACKGROUND
    )

    draw = ImageDraw.Draw(image)

    y_position = MARGIN

    for line in lines:
        draw.text(
            (MARGIN, y_position),
            line,
            fill=TEXT_COLOR,
            font=font
        )

        y_position += line_spacing

    image.save(output_path, format="PNG")

    rendered_text = "\n".join(lines)

    return rendered_text, image.width, image.height


# --------------------------------------------------
# 5. DATASET GENERATION
# --------------------------------------------------

def generate_dataset():

    print("\nSCRIBE AI - OCR BENCHMARK DATASET V1")
    print("-------------------------------------")

    # Check required resources.
    if not FONT_PATH.is_file():
        raise FileNotFoundError(
            f"Arial font not found: {FONT_PATH}"
        )

    if MANIFEST_PATH.exists():
        raise FileExistsError(
            f"Manifest already exists: {MANIFEST_PATH}\n"
            "Refusing to overwrite the existing dataset."
        )

    # Prepare directories.
    DATASET_DIR.mkdir(parents=True, exist_ok=True)
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)

    # Refuse to overwrite existing images.
    existing_images = list(IMAGE_DIR.glob("*.png"))

    if existing_images:
        raise FileExistsError(
            "Image directory already contains PNG files.\n"
            "Refusing to overwrite existing dataset images."
        )

    manifest = {
        "dataset_name": "SCRIBE AI OCR Benchmark",
        "dataset_version": "1.0",
        "dataset_type": "controlled_synthetic",
        "font": "Arial",
        "font_path": str(FONT_PATH),
        "image_width": IMAGE_WIDTH,
        "total_samples": 25,
        "samples": []
    }

    sample_number = 1

    for group in SAMPLES:

        category = group["category"]
        font_size = group["font_size"]

        for original_text in group["text"]:

            sample_id = f"sample_{sample_number:03d}"

            image_filename = f"{sample_id}.png"
            image_path = IMAGE_DIR / image_filename

            print(f"Generating {sample_id}...")

            rendered_text, width, height = generate_image(
                original_text,
                font_size,
                image_path
            )

            sample_data = {
                "sample_id": sample_id,
                "category": category,
                "font_size": font_size,
                "image_filename": image_filename,
                "image_path": str(
                    image_path.relative_to(PROJECT_ROOT)
                ),
                "reference_text": rendered_text,
                "image_width": width,
                "image_height": height
            }

            manifest["samples"].append(sample_data)

            sample_number += 1

    # Save ground-truth manifest without overwriting.
    with MANIFEST_PATH.open(
        "x",
        encoding="utf-8"
    ) as manifest_file:

        json.dump(
            manifest,
            manifest_file,
            indent=4,
            ensure_ascii=False
        )

    print("\nDataset generation completed!")
    print(f"Total samples: {len(manifest['samples'])}")
    print(f"Manifest: {MANIFEST_PATH}")
    print(f"Images: {IMAGE_DIR}")


# --------------------------------------------------
# 6. PROGRAM ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":
    generate_dataset()
