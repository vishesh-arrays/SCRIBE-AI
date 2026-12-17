
import csv
import json
import sys
from pathlib import Path

# Make the project root importable.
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
    / "ocr_benchmark_v2"
    / "manifest.json"
)

RESULT_DIR = (
    PROJECT_ROOT
    / "data"
    / "experiments"
    / "ocr_benchmark_v2"
    / "results"
)

CSV_PATH = RESULT_DIR / "tesseract_v2_results.csv"


# --------------------------------------------------
# 2. TEXT NORMALIZATION
# --------------------------------------------------

def normalize_text(text: str) -> str:
    """Normalize whitespace without changing content."""

    return " ".join(text.split())


# --------------------------------------------------
# 3. LOAD DATASET
# --------------------------------------------------

def load_manifest():

    if not MANIFEST_PATH.is_file():
        raise FileNotFoundError(
            f"Manifest not found: {MANIFEST_PATH}"
        )

    with MANIFEST_PATH.open(
        "r",
        encoding="utf-8"
    ) as file:

        manifest = json.load(file)

    samples = manifest.get("samples")

    if not isinstance(samples, list) or len(samples) != 125:
        raise ValueError(
            "Expected exactly 125 samples in Benchmark v2."
        )

    return samples


# --------------------------------------------------
# 4. RUN BENCHMARK
# --------------------------------------------------

def run_benchmark():

    print("\nSCRIBE AI - OCR BENCHMARK V2")
    print("----------------------------")

    samples = load_manifest()

    engine = TesseractEngine()

    if not engine.is_available():
        raise RuntimeError("Tesseract OCR is unavailable.")

    engine_version = engine.engine_version

    print(f"Engine: {engine.engine_name}")
    print(f"Version: {engine_version}")
    print(f"Samples: {len(samples)}")

    RESULT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    results = []

    for index, sample in enumerate(samples, start=1):

        sample_id = sample["sample_id"]
        category = sample["category"]

        image_path = (
            PROJECT_ROOT / sample["degraded_image_path"]
        )

        reference_text = sample["reference_text"]

        print(
            f"\n[{index}/{len(samples)}] "
            f"{sample_id} | {category}"
        )

        # Prepare a result that remains available
        # even if image processing fails.
        result = {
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
            "error": ""
        }

        if not image_path.is_file():

            result["error"] = "Image file missing."
            results.append(result)

            print("ERROR: Image file missing.")
            continue

        try:

            ocr_result = engine.recognize(image_path)

            result["status"] = ocr_result.status
            result["recognized_text"] = ocr_result.text
            result["confidence"] = ocr_result.confidence
            result["engine"] = ocr_result.engine_name
            result["engine_version"] = (
                ocr_result.engine_version
            )
            result["error"] = "; ".join(
                ocr_result.errors
            )

            if ocr_result.text.strip():

                reference = normalize_text(reference_text)
                hypothesis = normalize_text(ocr_result.text)

                metrics = evaluate_ocr(
                    reference,
                    hypothesis
                )

                result["cer"] = metrics["cer"]
                result["wer"] = metrics["wer"]

            else:

                if not result["error"]:
                    result["error"] = (
                        "OCR returned no usable text."
                    )

        except Exception as error:

            result["status"] = "failed"
            result["error"] = str(error)

        results.append(result)

        if result["cer"] is not None:

            print(
                f"Status: {result['status']} | "
                f"CER: {result['cer']:.4f} | "
                f"WER: {result['wer']:.4f}"
            )

        else:

            print(
                f"Status: {result['status']} | "
                "Metrics unavailable"
            )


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

    # Refuse to overwrite previous results.
    if CSV_PATH.exists():
        raise FileExistsError(
            f"Results file already exists: {CSV_PATH}\n"
            "Move or rename the old report before rerunning."
        )

    with CSV_PATH.open(
        "x",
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
    # 6. OVERALL RESULTS
    # --------------------------------------------------

    evaluated_results = [
        result for result in results
        if result["cer"] is not None
    ]

    failed_count = sum(
        result["status"] == "failed"
        for result in results
    )

    no_text_count = sum(
        result["status"] != "failed"
        and result["cer"] is None
        for result in results
    )

    print("\nOVERALL RESULTS")
    print("---------------")

    print(f"Total samples: {len(results)}")
    print(f"Evaluated samples: {len(evaluated_results)}")
    print(f"Failed samples: {failed_count}")
    print(f"No-text samples: {no_text_count}")

    if evaluated_results:

        average_cer = sum(
            result["cer"] for result in evaluated_results
        ) / len(evaluated_results)

        average_wer = sum(
            result["wer"] for result in evaluated_results
        ) / len(evaluated_results)

        corpus_metrics = evaluate_ocr_corpus(
            [
                normalize_text(result["reference_text"])
                for result in evaluated_results
            ],
            [
                normalize_text(result["recognized_text"])
                for result in evaluated_results
            ]
        )

        print(f"Mean sample CER: {average_cer:.4%}")
        print(f"Mean sample WER: {average_wer:.4%}")
        print(f"Corpus CER: {corpus_metrics['cer']:.4%}")
        print(f"Corpus WER: {corpus_metrics['wer']:.4%}")


    # --------------------------------------------------
    # 7. CATEGORY-WISE RESULTS
    # --------------------------------------------------

    categories = {}

    for result in results:

        category = result["category"]

        if category not in categories:
            categories[category] = []

        categories[category].append(result)

    print("\nCATEGORY-WISE RESULTS")
    print("---------------------")

    for category, category_samples in sorted(categories.items()):

        evaluated = [
            sample for sample in category_samples
            if sample["cer"] is not None
        ]

        category_failed = sum(
            sample["status"] == "failed"
            for sample in category_samples
        )

        print(f"\nCategory: {category}")
        print(f"Total samples: {len(category_samples)}")
        print(f"Evaluated samples: {len(evaluated)}")
        print(f"Failed samples: {category_failed}")

        if not evaluated:
            print("No usable OCR results.")
            continue

        category_cer = sum(
            sample["cer"] for sample in evaluated
        ) / len(evaluated)

        category_wer = sum(
            sample["wer"] for sample in evaluated
        ) / len(evaluated)

        category_corpus = evaluate_ocr_corpus(
            [
                normalize_text(sample["reference_text"])
                for sample in evaluated
            ],
            [
                normalize_text(sample["recognized_text"])
                for sample in evaluated
            ]
        )

        print(f"Mean sample CER: {category_cer:.4%}")
        print(f"Mean sample WER: {category_wer:.4%}")
        print(f"Corpus CER: {category_corpus['cer']:.4%}")
        print(f"Corpus WER: {category_corpus['wer']:.4%}")

    print(f"\nCSV report saved to:\n{CSV_PATH}")


# --------------------------------------------------
# 8. PROGRAM ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":
    run_benchmark()
