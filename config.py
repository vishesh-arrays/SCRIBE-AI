"""Central configuration for SCRIBE AI."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "data"
UPLOADS_DIR = DATA_DIR / "uploads"
ORIGINALS_DIR = DATA_DIR / "originals"
PROCESSED_DIR = DATA_DIR / "processed"
EXTRACTED_TEXT_DIR = DATA_DIR / "extracted_text"
PAGE_IMAGES_DIR = DATA_DIR / "page_images"

SUPPORTED_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png", ".docx", ".pptx", ".txt"}
