
# Changelog
## 0.3.0 — OCR foundation and benchmark v1

### Added
- Structured OCR result models with success, partial, and failed statuses.
- Abstract OCR engine interface for replaceable OCR backends.
- Tesseract OCR adapter with text, word-level confidence, and bounding-box extraction.
- OCR pipeline with structured error handling.
- Character Error Rate (CER) and Word Error Rate (WER) evaluation.
- Corpus-level OCR evaluation across multiple samples.
- Synthetic OCR benchmark dataset v1 containing 25 images across five categories.
- Benchmark runner with overall and category-wise metrics.
- CSV export of individual OCR sample results.

### Benchmark results
- 25 samples processed successfully.
- 0 OCR execution failures.
- Mean sample CER: 0.5000%.
- Mean sample WER: 2.3636%.
- Corpus CER: 0.1190%.
- Corpus WER: 0.8511%.

### Validation
- Full regression suite: 169 tests passed.

### Limitations
- Benchmark uses clean, synthetic Arial images.
- Real-world scanned documents and handwriting have not yet been evaluated.
- OCR accuracy must not be generalized from this dataset alone.
## 0.2.0 - Ingestion and preprocessing foundation

### Added
- File detection for supported document formats.
- File validation.
- PDF, image, DOCX, PPTX and TXT loading.
- Structured document representation.
- Document ingestion pipeline.
- SQLite document registry.
- Ingestion service.
- Image property analysis.
- EXIF orientation analysis.
- Image normalization.
- Image preprocessing pipeline.
- Unit tests for implemented modules.

### Verification
- Full test suite: 119 tests passed.
- Image-related tests: 35 tests passed.
- All eight EXIF orientation values tested.

### Next
- OCR adapter architecture.
- Printed-text recognition baseline.
- Handwriting recognition benchmarking.
