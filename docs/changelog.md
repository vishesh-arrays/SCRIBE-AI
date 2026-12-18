# Changelog

## 0.4.0 — OCR Experiments and Image Enhancement

### Added
- Synthetic OCR degradation benchmark v2 with 125 images.
- Low-contrast, noise, blur, low-resolution and combined degradation categories.
- Image enhancement experiments covering contrast, denoising, sharpening and upscaling.
- Enhancement result analysis and reporting.
- Real-world handwritten document evaluation workflow.
- Dataset extraction and validation utilities.

### Findings
- No fixed enhancement method consistently improved OCR performance.
- The original images performed best overall in the synthetic enhancement experiment.
- Initial handwritten document testing demonstrated the limitations of general-purpose Tesseract OCR for handwriting.
- Initial seven-page handwritten document evaluation was conducted using Tesseract.
- The first evaluated page produced CER of 91.56% and WER of 98.45%.
- These results are specific to one handwritten sample and are not general performance estimates.

## 0.3.0 — OCR Foundation and Benchmark v1

### Added
- Structured OCR result models.
- Abstract OCR engine interface.
- Tesseract OCR adapter.
- OCR pipeline with structured error handling.
- Character Error Rate (CER) and Word Error Rate (WER).
- Corpus-level OCR evaluation.
- Synthetic OCR benchmark v1 with 25 images.
- Benchmark runner and CSV export.

### Benchmark Results
- 25 samples processed.
- 0 OCR execution failures.
- Mean sample CER: 0.5000%.
- Mean sample WER: 2.3636%.
- Corpus CER: 0.1190%.
- Corpus WER: 0.8511%.

### Limitations
- Benchmark uses clean, synthetic Arial images.
- Results cannot be generalized to handwriting or real-world documents.

## 0.2.0 — Ingestion and Preprocessing Foundation

### Added
- File detection and validation.
- PDF, image, DOCX, PPTX and TXT loading.
- Structured document representation.
- Document ingestion pipeline.
- SQLite document registry.
- Image analysis and EXIF orientation analysis.
- Image normalization and preprocessing pipeline.
- Unit tests for implemented modules.
