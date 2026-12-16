
# Known Issues and Limitations

## Current Limitations

1. OCR and handwriting recognition have not yet been implemented.
2. DOCX headers and footers are not currently extracted.
3. PPTX speaker notes and embedded images are not currently extracted.
4. PDF pages without extractable text require future OCR processing.
5. Image quality measurements are indicators, not definitive recognition-quality scores.

## Environment Notes

- PyMuPDF could not be used in the current Windows environment because its native module was blocked by an application-control policy.
- PDF processing currently uses pypdf.

## Issue Tracking

For every new issue, record:
- Reproduction steps
- Expected behavior
- Actual behavior
- Root cause
- Fix
- Verification tests
