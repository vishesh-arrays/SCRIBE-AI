# SCRIBE AI - OCR Experiments

This document records OCR experiments, benchmark results, preprocessing evaluations, observations, and limitations for SCRIBE AI.

---

## Experiment 001: Tesseract Printed Text Baseline

**Engine:** Tesseract  
**Version:** 5.5.3.20260724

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

**Average CER:** 0.87%  
**Average WER:** 6.61%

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

Tesseract is operational as the initial printed-text OCR baseline. A larger evaluation dataset is required before making accuracy claims.

---

## OCR Benchmark v1 - Tesseract

### Environment

- OCR engine: Tesseract
- Version: 5.5.3.20260724
- Dataset: OCR Benchmark v1
- Samples: 25
- Categories: 5
- Font: Arial
- Image format: PNG
- Recognition failures: 0

### Dataset Categories

Five categories with five samples each:

- Small printed text
- Medium printed text
- Large printed text
- Multi-line paragraphs
- Numbers and punctuation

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
| Multi-line paragraph | 5 | 0.0000% | 0.0000% |
| Numbers and punctuation | 5 | 0.0000% | 0.0000% |

### Observed Recognition Errors

Two samples contained recognition errors:

- sample_002: uppercase `I` recognized as lowercase `l`.
- sample_011: uppercase `I` recognized as lowercase `l`.

Both samples reported an OCR confidence of 96.0%.

This demonstrates that a high OCR confidence score does not guarantee completely correct recognition.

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

---

## OCR Benchmark v2 - Image Degradation Evaluation

### Objective

Evaluate how different image degradation conditions affect Tesseract OCR performance.

The original 25 samples from Benchmark v1 were used to generate degraded versions.

### Dataset

| Property | Value |
|---|---:|
| Original samples | 25 |
| Degradation categories | 5 |
| Samples per category | 25 |
| Total degraded images | 125 |
| OCR engine | Tesseract |
| Recognition failures | 0 |

### Degradation Categories

| Category | Applied transformation |
|---|---|
| Low contrast | Contrast factor: 0.35 |
| Gaussian noise | Noise sigma: 18 |
| Gaussian blur | Blur radius: 1.2 |
| Low resolution | Downsample scale: 0.35, then resize to original dimensions |
| Combined | Contrast 0.45, noise sigma 12, blur radius 0.7, downsample scale 0.50 |

A fixed random seed was used for reproducibility.

### Overall Results

| Metric | Result |
|---|---:|
| Total evaluations | 125 |
| Successful evaluations | 125 |
| OCR failures | 0 |
| Mean sample CER | 0.5940% |
| Mean sample WER | 2.7669% |
| Corpus CER | 0.2143% |
| Corpus WER | 1.2766% |

### Category-wise Mean Sample Results

| Category | Mean CER | Mean WER |
|---|---:|---:|
| Low contrast | 0.5000% | 2.3636% |
| Gaussian noise | 0.5000% | 2.3636% |
| Gaussian blur | 0.5000% | 2.3636% |
| Low resolution | 0.9698% | 4.3798% |
| Combined | 0.5000% | 2.3636% |

### Observations

- Tesseract performed consistently on the tested low-contrast, noisy, blurred, and combined images.
- Low-resolution images produced the highest error rates.
- The same two samples that contained errors in Benchmark v1 continued to show recognition problems in most degradation categories.
- High confidence values did not always correspond to correct recognition.

### Conclusion

In this synthetic benchmark, reduced image resolution had a greater negative impact on OCR accuracy than the other tested degradation conditions.

These results are specific to the generated dataset and should not be treated as general OCR performance measurements.

Results CSV:

`data/experiments/ocr_benchmark_v2/results/tesseract_v2_results.csv`

---

## OCR Enhancement Experiment

### Objective

Evaluate whether image preprocessing improves OCR accuracy on the degraded Benchmark v2 images.

Four enhancement methods were compared against the original degraded images.

### Experimental Design

Each of the 125 degraded images was evaluated under five conditions:

1. Control - original degraded image without enhancement.
2. Contrast - increased contrast.
3. Denoise - median filtering.
4. Sharpen - unsharp masking.
5. Upscale - enlargement using LANCZOS resampling.

**Total evaluations:** 625

### Enhancement Settings

| Method | Configuration |
|---|---|
| Contrast | Contrast factor: 1.5 |
| Denoise | Median filter, size 3 |
| Sharpen | Unsharp mask, radius 2, percent 150, threshold 3 |
| Upscale | 2× enlargement using LANCZOS |

The original source images were preserved. Enhanced images were saved separately.

### Overall Results

| Method | Mean CER | Mean WER | Corpus CER | Corpus WER | OCR Failures |
|---|---:|---:|---:|---:|---:|
| Control | 0.5940% | 2.7669% | 0.2143% | 1.2766% | 0 |
| Contrast | 0.6168% | 2.8396% | 0.2381% | 1.3617% | 0 |
| Denoise | 0.7962% | 4.0405% | 0.4167% | 2.6383% | 0 |
| Sharpen | 5.7757% | 8.9164% | 3.9762% | 6.1277% | 6 |
| Upscale | 1.4762% | 3.9362% | 1.1071% | 2.2979% | 1 |

Lower CER and WER indicate better recognition accuracy.

### Paired Improvement Analysis

Each enhanced result was compared with its matching control result.

| Method | Improved | Unchanged | Worsened |
|---|---:|---:|---:|
| Contrast | 0 | 123 | 2 |
| Denoise | 2 | 110 | 13 |
| Sharpen | 0 | 113 | 12 |
| Upscale | 2 | 117 | 6 |

### Failure Analysis

Seven OCR failures occurred:

- Six failures: Gaussian noise + sharpen.
- One failure: Low resolution + upscale.

All seven cases had successful image enhancement operations, but Tesseract failed to recognize text afterward.

This shows that successful preprocessing does not necessarily mean successful OCR.

### Category-wise Mean Sample CER

| Category | Control | Contrast | Denoise | Sharpen | Upscale |
|---|---:|---:|---:|---:|---:|
| Combined | 0.5000% | 0.5000% | 0.5000% | 0.6429% | 0.5657% |
| Gaussian blur | 0.5000% | 0.5000% | 0.5000% | 0.5000% | 0.5000% |
| Gaussian noise | 0.5000% | 0.5000% | 0.7867% | 24.0556% | 0.6212% |
| Low contrast | 0.5000% | 0.5000% | 0.8958% | 0.5000% | 0.5000% |
| Low resolution | 0.9698% | 1.0840% | 1.2983% | 3.1802% | 5.1943% |

### Observations

**Contrast**

- Produced almost identical results to the control.
- No samples improved.
- Two samples worsened.

**Denoise**

- Increased overall error rates.
- Two samples improved, while thirteen worsened.
- Filtering may remove useful character details along with noise.

**Sharpen**

- Produced the worst overall results.
- Six OCR failures occurred in the Gaussian noise category.
- The tested sharpening settings were unsuitable for these noisy images.

**Upscale**

- Did not improve overall OCR accuracy.
- One OCR failure occurred.
- Enlarging a low-resolution image cannot reliably restore information that was already lost.

### Conclusion

None of the four tested enhancement methods improved overall OCR accuracy compared with the original degraded images.

The control condition achieved the best overall results.

This experiment demonstrates that image preprocessing should not automatically be applied to every document. Enhancement methods need to be evaluated against actual OCR accuracy rather than visual appearance alone.

A future SCRIBE AI pipeline should investigate image-quality analysis and selective preprocessing rather than applying fixed enhancement operations universally.

### Experiment Limitations

- Only synthetic printed text was evaluated.
- All original images used Arial.
- Only 25 original samples were used.
- Only one OCR engine was tested.
- Each enhancement method used one fixed configuration.
- No real-world scanned documents or handwriting were included.
- Results cannot establish the effectiveness of these methods on other document types.

### Generated Analysis Files

Output directory:

`data/experiments/ocr_enhancement/analysis/`

| File | Description |
|---|---|
| `analysis_report.txt` | Overall experimental findings |
| `analysis_summary.csv` | Method-wise metrics |
| `failure_analysis.csv` | Failed OCR cases |
| `cer_comparison.png` | CER comparison |
| `wer_comparison.png` | WER comparison |
| `category_heatmap.png` | Category-wise performance |
| `enhancement_impact.png` | Enhancement impact visualization |

Raw experiment results:

`data/experiments/ocr_enhancement/results/enhancement_results.csv`

---

## Overall Project Findings

The experiments establish an initial quantitative baseline for SCRIBE AI's printed-text OCR system.

Key findings:

1. Tesseract is operational and performs well on the tested clean synthetic printed text.
2. Reduced image resolution negatively affected recognition accuracy.
3. High OCR confidence does not guarantee correct text recognition.
4. Fixed contrast, denoising, sharpening, and upscaling settings did not improve overall accuracy in the enhancement experiment.
5. Preprocessing should be evaluated selectively rather than assumed to improve OCR.
6. Real-world documents and handwriting require separate evaluation datasets.

**Current direction:** Preserve original images, retain raw OCR output, evaluate preprocessing methods independently, and investigate alternative OCR engines and handwriting recognition.

