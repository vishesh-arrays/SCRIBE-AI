
# Changelog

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
