
# SCRIBE AI Architecture

## Project Goal

SCRIBE AI is a document-intelligence system designed to ingest documents, recognize printed and handwritten content, reconstruct structured notes, and eventually support document-grounded question answering.

## Current Architecture

### 1. Document Ingestion — Implemented
- File detection and validation
- PDF, image, DOCX, PPTX and TXT loading
- Document structure extraction
- Ingestion pipeline
- SQLite document registration

### 2. Image Preprocessing — Implemented
- Image property analysis
- EXIF orientation analysis
- Image normalization
- Image preprocessing pipeline
- Image enhancement experiments

### 3. OCR and Handwriting Recognition

**Implemented:**
- Replaceable OCR engine interface
- Tesseract printed-text recognition adapter
- Structured OCR results
- OCR processing pipeline
- Character Error Rate (CER) and Word Error Rate (WER)
- Synthetic OCR benchmarking

**In development:**
- Handwriting recognition
- Text-line segmentation
- Deep-learning-based recognition
- Additional OCR engine comparisons

### 4. Text Reconstruction — Planned
- Reading-order reconstruction
- Paragraph and heading detection
- Table and list reconstruction
- Separation of raw and corrected text

### 5. Document Intelligence — Planned
- Summarization
- Keyword and topic extraction
- Question generation
- Document-grounded question answering

## Architectural Principles

- Keep modules independently testable.
- Preserve original documents.
- Keep raw extracted text separate from corrected text.
- Preserve page-level processing status.
- Report failures explicitly.
- Keep recognition engines replaceable.
- Evaluate recognition quality using measurable metrics.
- Avoid assuming image enhancement improves recognition.
