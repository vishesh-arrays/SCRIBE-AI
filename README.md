# SCRIBE AI

SCRIBE AI is an open-source document intelligence project focused on document ingestion, image preprocessing, OCR evaluation, and eventually handwritten text recognition.

The long-term goal is to convert printed documents and handwritten notes into structured, searchable knowledge.

## Current Development Status

### Implemented
- File detection and format validation
- PDF, JPG, JPEG, PNG, DOCX, PPTX, and TXT ingestion
- Document structure extraction
- SQLite document registry
- Image analysis
- EXIF orientation analysis
- Image normalization and preprocessing
- Image enhancement experiments
- Tesseract OCR integration
- OCR pipeline and structured OCR results
- Character Error Rate (CER) and Word Error Rate (WER) evaluation
- Synthetic OCR benchmarking and experiment analysis

### In Development
- Handwritten text recognition
- Text-line segmentation
- Deep-learning-based handwriting recognition
- Improved document layout analysis

**Important:** The project is under active development. Not every module is integrated into a complete end-user application yet.

## Technology Stack

- Python 3.10+
- Tesseract OCR
- Pillow
- pypdf
- python-docx
- python-pptx
- pytesseract
- SQLite

## Installation

### 1. Clone the repository

```powershell
git clone https://github.com/vishesh-arrays/SCRIBE-AI.git
cd SCRIBE-AI
```

### 2. Install Python dependencies

```powershell
python -m pip install -r requirements.txt
```

### 3. Install Tesseract OCR

Tesseract is a separate system application and must be installed independently.

After installation, ensure that the Tesseract executable path is correctly configured in:

`src/ocr/tesseract_engine.py`

### 4. Run the project

```powershell
python main.py
```

**Note:** The current entry point is a project initialization placeholder, not yet a complete graphical OCR application.

## Running Tests

Run the test suite:

```powershell
python -m unittest discover -s tests -v
```

## OCR Experiments

The `experiments/` directory contains scripts for:

- Synthetic OCR dataset generation
- OCR benchmark evaluation
- Image degradation experiments
- Image enhancement comparisons
- OCR metric analysis

Experimental datasets and generated outputs are not included in the repository by default.

## Development Principles

- Original documents must remain unchanged.
- Raw extracted text and AI-corrected text must remain separate.
- Processing failures must be reported rather than silently ignored.
- OCR engines must be evaluated using measurable metrics.
- Modules must be tested independently before integration.
- Preprocessing should be evaluated rather than assumed to improve recognition.

## Project Roadmap

1. Complete document ingestion and preprocessing foundations.
2. Improve printed OCR evaluation.
3. Develop handwritten text-line segmentation.
4. Experiment with CRNN-based handwriting recognition.
5. Integrate handwriting recognition into the document pipeline.
6. Develop searchable document intelligence features.

## Contributing

Contributions, suggestions, bug reports, and ideas are welcome.

If you find an issue or have an improvement in mind, please open a GitHub issue to discuss it.

## Project Status

SCRIBE AI is an actively developed learning and engineering project. Its ingestion, preprocessing, OCR integration, and evaluation foundations are implemented. Handwriting recognition remains a major development goal.
