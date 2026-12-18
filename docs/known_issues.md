
# Known Issues

## Current Limitations

### OCR and Handwriting Recognition
- Tesseract is currently the only implemented OCR engine.
- Synthetic OCR benchmarking uses a limited dataset of 25 clean Arial samples.
- A separate 125-image synthetic degradation benchmark has also been conducted.
- Initial real-world handwritten document evaluation showed very poor recognition accuracy.
- Handwriting recognition is not yet implemented.
- Recognition accuracy varies with image quality, handwriting style, layout, resolution and language.
- High OCR confidence does not guarantee that recognized text is correct.
- Only English (`eng`) and orientation/script detection (`osd`) are currently available through the configured Tesseract installation.
- Fixed image enhancement settings do not consistently improve OCR accuracy.

### Document Extraction
- DOCX headers and footers are not currently extracted.
- PPTX speaker notes and text embedded inside images are not currently extracted.
- PDF pages without extractable text are marked as requiring OCR.
- Image quality analysis provides indicators, not a guarantee of OCR readability.

### Environment
- PyMuPDF (`fitz`) is unavailable in the current Windows environment due to application-control restrictions.
- PDF processing uses `pypdf` instead.
- Tesseract must be installed separately from Python dependencies and configured correctly.
