
# SCRIBE AI Architecture

## Project Goal

SCRIBE AI is a document-intelligence system designed to ingest documents, recognize handwritten and printed content, reconstruct structured notes, and support document-grounded question answering.

## Current Architecture

### 1. Document Ingestion
- File detection
- File validation
- Document loading
- Ingestion pipeline
- Document registration

### 2. Image Preprocessing
- Image property analysis
- EXIF orientation analysis
- Image normalization
- Image preprocessing pipeline

### 3. OCR and Handwriting Recognition
Planned:
- OCR engine adapters
- Printed-text recognition baseline
- Handwriting recognition benchmarking
- Recognition quality evaluation

### 4. Text Reconstruction
Planned:
- Reading-order reconstruction
- Paragraph and heading detection
- Table and list reconstruction
- Separation of raw and corrected text

### 5. Document Intelligence
Planned:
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
