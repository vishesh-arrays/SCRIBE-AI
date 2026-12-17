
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


## OCR Benchmark v1 — Tesseract

### Environment
- OCR engine: Tesseract
- Version: 5.5.3.20260724
- Dataset: OCR Benchmark v1
- Samples: 25
- Categories: 5
- Font: Arial
- Image format: PNG
- Recognition failures: 0

### Overall Results

| Metric | Result |
|---|---:|
| Mean sample CER | 0.5000% |
| Mean sample WER | 2.3636% |
| Corpus CER | 0.1190% |
| Corpus WER | 0.8511% |

### Category-wise Corpus Results

| Category | Samples | Corpus CER | Corpus WER |
|---|---:|---:|---:|
| Large printed | 5 | 1.2048% | 9.0909% |
| Small printed | 5 | 0.2809% | 1.9608% |
| Medium printed | 5 | 0.0000% | 0.0000% |
| Multiline paragraph | 5 | 0.0000% | 0.0000% |
| Numbers and punctuation | 5 | 0.0000% | 0.0000% |

### Observed Recognition Errors

Two samples contained recognition errors:

- sample_002: uppercase `I` recognized as lowercase `l`.
- sample_011: uppercase `I` recognized as lowercase `l`.

Both samples reported an OCR confidence of 96.0%.

### Limitations

- Dataset contains only 25 synthetic samples.
- Images use clean backgrounds and Arial fonts.
- Results do not establish accuracy on real-world scanned documents.
- No handwriting recognition has been evaluated.
- Results should not be generalized to other fonts, image qualities, or document types.

### Evaluation Method

- CER: Character Error Rate.
- WER: Word Error Rate.
- Mean sample metrics: arithmetic mean of individual sample error rates.
- Corpus metrics: total edit distance divided by total reference characters or words.
- Whitespace is normalized before evaluation.
- Recognition errors are preserved in the CSV report.

Results CSV:
`data/experiments/ocr_benchmark_v1/results/tesseract_results.csv`
