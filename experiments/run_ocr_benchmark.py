
import csv
import json
import sys
from pathlib import Path

# Make the project root importable when running this script directly.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ocr.tesseract_engine import TesseractEngine
from src.evaluation.ocr_metrics import (
    evaluate_ocr,
    evaluate_ocr_corpus
)

# --------------------------------------------------
# 1. PATHS
# --------------------------------------------------

MANIFEST_PATH = (
    PROJECT_ROOT
    / "experiments"
    / "datasets"
    / "ocr_benchmark_v1"
    / "manifest.json"
)

RESULT_DIR = (
    PROJECT_ROOT
    / "data"
    / "experiments"
    / "ocr_benchmark_v1"
    / "results"
)

CSV_PATH = RESULT_DIR / "tesseract_results.csv"


# --------------------------------------------------
# 2. TEXT NORMALIZATION
# --------------------------------------------------

def normalize_text(text: str) -> str:
    """
    Normalize whitespace without changing letters,
    numbers, or punctuation.
    """

    return " ".join(text.split())


# --------------------------------------------------
# 3. LOAD DATASET
# --------------------------------------------------

def load_manifest():
    if not MANIFEST_PATH.is_file():
        raise FileNotFoundError(
            f"Dataset manifest not found: {MANIFEST_PATH}"
        )

    with MANIFEST_PATH.open(
        "r",
        encoding="utf-8"
    ) as file:
        manifest = json.load(file)

    samples = manifest.get("samples")

    if not isinstance(samples, list) or not samples:
        raise ValueError("Manifest contains no valid samples.")

    return samples


# --------------------------------------------------
# 4. RUN BENCHMARK
# --------------------------------------------------

def run_benchmark():

    print("\nSCRIBE AI - TESSERACT OCR BENCHMARK")
    print("-----------------------------------")

    samples = load_manifest()

    engine = TesseractEngine()

    if not engine.is_available():
        raise RuntimeError("Tesseract OCR is unavailable.")

    engine_version = engine.engine_version

    print(f"Engine: {engine.engine_name}")
    print(f"Version: {engine_version}")
    print(f"Samples: {len(samples)}")

    RESULT_DIR.mkdir(parents=True, exist_ok=True)

    results = []

    for index, sample in enumerate(samples, start=1):

        sample_id = sample["sample_id"]
        category = sample["category"]

        image_path = PROJECT_ROOT / sample["image_path"]

        reference_text = sample["reference_text"]

        print(
            f"\n[{index}/{len(samples)}] "
            f"Processing {sample_id}..."
        )

        if not image_path.is_file():
            print("ERROR: Image file missing.")

            results.append({
                "sample_id": sample_id,
                "category": category,
                "status": "failed",
                "reference_text": reference_text,
                "recognized_text": "",
                "cer": None,
                "wer": None,
                "confidence": None,
                "engine": engine.engine_name,
                "engine_version": engine_version,
                "error": "Image file missing."
            })

            continue

        ocr_result = engine.recognize(image_path)

        # Calculate metrics only when OCR returned usable text.
        if ocr_result.text.strip():

            reference = normalize_text(reference_text)
            hypothesis = normalize_text(ocr_result.text)

            metrics = evaluate_ocr(
                reference,
                hypothesis
            )

            cer = metrics["cer"]
            wer = metrics["wer"]

        else:
            cer = None
            wer = None

        error_message = "; ".join(ocr_result.errors)

        result = {
            "sample_id": sample_id,
            "category": category,
            "status": ocr_result.status,
            "reference_text": reference_text,
            "recognized_text": ocr_result.text,
            "cer": cer,
            "wer": wer,
            "confidence": ocr_result.confidence,
            "engine": ocr_result.engine_name,
            "engine_version": ocr_result.engine_version,
            "error": error_message
        }

        results.append(result)

        if cer is not None:
            print(
                f"Status: {ocr_result.status} | "
                f"CER: {cer:.4f} | "
                f"WER: {wer:.4f}"
            )
        else:
            print(f"Status: {ocr_result.status}")

    # --------------------------------------------------
    # 5. EXPORT CSV
    # --------------------------------------------------

    fieldnames = [
        "sample_id",
        "category",
        "status",
        "reference_text",
        "recognized_text",
        "cer",
        "wer",
        "confidence",
        "engine",
        "engine_version",
        "error"
    ]

    with CSV_PATH.open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as csv_file:

        writer = csv.DictWriter(
            csv_file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(results)

    # --------------------------------------------------
    # 6. SUMMARY
    # --------------------------------------------------

    
    successful_results = [
        result for result in results
        if result["cer"] is not None
    ]

    failed_count = sum(
        result["status"] == "failed"
        for result in results
    )

    if successful_results:
        average_cer = (
            sum(result["cer"] for result in successful_results)
            / len(successful_results)
        )

        average_wer = (
            sum(result["wer"] for result in successful_results)
            / len(successful_results)
        )
        corpus_metrics = evaluate_ocr_corpus(
            [
                normalize_text(result["reference_text"])
                for result in successful_results
            ],
            [
                normalize_text(result["recognized_text"])
                for result in successful_results
            ]
        )

        corpus_cer = corpus_metrics["cer"]
        corpus_wer = corpus_metrics["wer"]
        print("\nOVERALL RESULTS")
        print("---------------")
        print(f"Evaluated samples: {len(successful_results)}")
        print(f"Failed samples: {failed_count}")
        print(f"Mean sample CER: {average_cer:.4%}")
        print(f"Mean sample WER: {average_wer:.4%}")

    # Category-wise evaluation
    
    # Category-wise evaluation
    categories = {}

    for result in results:
        category = result["category"]

        if category not in categories:
            categories[category] = []

        if result["cer"] is not None:
            categories[category].append(result)

    print("\nCATEGORY-WISE RESULTS")
    print("---------------------")

    for category, category_samples in sorted(categories.items()):
        evaluated = len(category_samples)

        if evaluated == 0:
            print(f"\n{category}: No evaluated samples")
            continue

        category_cer = (
            sum(sample["cer"] for sample in category_samples)
            / evaluated
        )

        category_wer = (
            sum(sample["wer"] for sample in category_samples)
            / evaluated
        )

        category_corpus_metrics = evaluate_ocr_corpus(
            [
                normalize_text(sample["reference_text"])
                for sample in category_samples
            ],
            [
                normalize_text(sample["recognized_text"])
                for sample in category_samples
            ]
        )

        print(f"\nCategory: {category}")
        print(f"Evaluated samples: {evaluated}")
        print(f"Mean sample CER: {category_cer:.4%}")
        print(f"Mean sample WER: {category_wer:.4%}")
        print(
            f"Corpus CER: {category_corpus_metrics['cer']:.4%}"
        )
        print(
            f"Corpus WER: {category_corpus_metrics['wer']:.4%}"
        )
    print(f"\nCSV report saved to:\n{CSV_PATH}")


if __name__ == "__main__":
    run_benchmark()