# SCRIBE AI

SCRIBE AI is a document-intelligence project focused on processing documents, preparing images for text recognition, and eventually converting handwritten notes into structured, searchable knowledge.

## Current Development Status

**Completed foundations:**
- File detection and format validation
- PDF, image, DOCX, PPTX, and TXT ingestion
- Document structure extraction
- SQLite document registry
- Image analysis
- EXIF orientation analysis
- Image normalization
- Image preprocessing pipeline

**In development:** OCR and handwriting recognition.

## Project Setup

Requirements:
- Python 3.10+
- Dependencies listed in `requirements.txt`

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Run the project:

```powershell
python main.py
```

## Run Tests

Run the complete test suite:

```powershell
python -m unittest discover -s tests -v
```

## Development Principles

- Original documents remain unchanged.
- Raw extracted text and AI-corrected text will remain separate.
- Processing failures must be reported rather than silently ignored.
- Recognition engines will be evaluated through measurable tests.
- Modules are tested independently before integration.

## Project Status

The ingestion and image-preprocessing foundations are implemented. The next major milestone is OCR and handwriting recognition benchmarking.