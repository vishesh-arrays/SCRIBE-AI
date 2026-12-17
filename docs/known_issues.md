# Known Issues

## Current Limitations

### OCR
- Tesseract is currently the only implemented OCR engine.
- OCR has been evaluated only on a small synthetic dataset of 25 clean Arial images.
- Real-world scanned documents, photographs, and handwriting have not yet been evaluated.
- Handwriting recognition is not implemented.
- Recognition accuracy may vary with image quality, font, layout, resolution, and language.
- High OCR confidence does not guarantee that recognized text is correct.
- Only English (`eng`) and orientation/script detection (`osd`) are currently available through the configured Tesseract installation.

### Document Extraction
- DOCX headers and footers are not currently extracted.
- PPTX speaker notes and text embedded inside images are not currently extracted.
- PDF pages without extractable text are marked as requiring OCR.
- Image quality analysis provides indicators, not a guarantee of OCR readability.

### Environment
- PyMuPDF (`fitz`) is unavailable in the current Windows environment due to application-control restrictions. PDF processing uses `pypdf` instead.