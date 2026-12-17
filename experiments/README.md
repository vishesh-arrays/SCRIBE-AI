
# SCRIBE AI - OCR Experiments

## Experiment 001: Tesseract Printed Text Baseline

Engine: Tesseract
Version: 5.5.3.20260724

### Environment

- Python 3.10.6
- Pillow
- pytesseract
- Windows 11

### Dataset

Three synthetic printed-text images generated using Arial.

### Results

| Test | CER | WER |
|---|---:|---:|
| Small printed text | 1.92% | 14.29% |
| Medium printed text | 0.00% | 0.00% |
| Multi-line text | 0.68% | 5.56% |

Average CER: 0.87%

Average WER: 6.61%

### Observations

- All three recognition attempts succeeded.
- Tesseract confused uppercase I with lowercase l.
- Medium-sized text was recognized exactly.
- Word-level error rate was higher than character-level error rate.

### Limitations

- Only three synthetic samples.
- One font family.
- Clean white backgrounds.
- No handwriting evaluation.
- Results do not represent general document accuracy.

### Conclusion

Tesseract is operational as the initial printed-text OCR baseline.
A larger evaluation dataset is required before making accuracy claims.
