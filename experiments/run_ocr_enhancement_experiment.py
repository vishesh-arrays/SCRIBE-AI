
"""Compare OCR performance before and after image enhancement."""

import csv
import json
from pathlib import Path

from src.evaluation.ocr_metrics import evaluate_ocr
from src.ocr.tesseract_engine import TesseractEngine
from src.preprocessing.image_enhancer import ImageEnhancer


PROJECT_ROOT = Path(__file__).resolve().parents[1]

MANIFEST_PATH = (
    PROJECT_ROOT
    / "experiments"
    / "datasets"
    / "ocr_benchmark_v2"
    / "manifest.json"
)

OUTPUT_ROOT = (
    PROJECT_ROOT
    / "data"
    / "experiments"
    / "ocr_enhancement"
)

RESULTS_DIR = OUTPUT_ROOT / "results"
CSV_PATH = RESULTS_DIR / "enhancement_results.csv"

METHODS = [
    "contrast",
    "denoise",
    "sharpen",
    "upscale",
]

EXPECTED_SAMPLES = 125



def load_manifest():
    print("Loading benchmark manifest...")

    if not MANIFEST_PATH.is_file():
        raise FileNotFoundError(
            f"Benchmark manifest not found: {MANIFEST_PATH}"
        )

    with MANIFEST_PATH.open("r", encoding="utf-8") as file:
        manifest = json.load(file)

    samples = manifest.get("samples")

    if not isinstance(samples, list):
        raise ValueError("Manifest must contain a 'samples' list.")

    if len(samples) != 125:
        raise ValueError(
            f"Expected 125 samples, found {len(samples)}."
        )

    required_fields = {
        "sample_id",
        "category",
        "degraded_image_path",
        "reference_text",
    }

    seen_ids = set()
    valid_samples = []

    for index, sample in enumerate(samples, start=1):
        if not isinstance(sample, dict):
            raise ValueError(
                f"Sample at position {index} must be a dictionary."
            )

        missing_fields = required_fields - sample.keys()

        if missing_fields:
            raise ValueError(
                f"Sample at position {index} is missing fields: "
                f"{sorted(missing_fields)}"
            )

        sample_id = sample["sample_id"]
        category = sample["category"]
        reference_text = sample["reference_text"]

        if not isinstance(sample_id, str) or not sample_id.strip():
            raise ValueError(
                f"Invalid sample ID at position {index}."
            )

        if not isinstance(category, str) or not category.strip():
            raise ValueError(
                f"Invalid category for sample {sample_id}."
            )

        if not isinstance(reference_text, str) or not reference_text.strip():
            raise ValueError(
                f"Empty reference text for sample {sample_id}."
            )

        unique_key = (sample_id, category)

        if unique_key in seen_ids:
            raise ValueError(
                f"Duplicate sample/category combination: {unique_key}"
            )

        seen_ids.add(unique_key)
        valid_samples.append(sample)

    if len(seen_ids) != 125:
        raise ValueError("Manifest contains duplicate sample/category combinations.")

    print(f"Loaded {len(valid_samples)} benchmark samples.")
    return valid_samples


def evaluate_image(
    engine,
    sample,
    condition,
    image_path,
    enhancement_status,
    enhancement_error="",
):
    """Run OCR and calculate metrics for one image."""

    row = {
        "sample_id": sample["sample_id"],
        "category": sample["category"],
        "condition": condition,
        "image_path": str(image_path),
        "enhancement_status": enhancement_status,
        "enhancement_error": enhancement_error,
        "ocr_status": "not_run",
        "recognized_text": "",
        "confidence": "",
        "cer": "",
        "wer": "",
        "ocr_error": "",
        "engine": engine.engine_name,
        "engine_version": "",
    }

    try:
        result = engine.recognize(image_path)

        row["ocr_status"] = result.status
        row["recognized_text"] = result.text
        row["confidence"] = (
            result.confidence
            if result.confidence is not None
            else ""
        )
        row["engine_version"] = (
            result.engine_version or ""
        )
        row["ocr_error"] = "; ".join(
            result.errors or []
        )

        # Even an empty OCR result can be evaluated.
        # This records the full recognition failure in CER/WER.
        metrics = evaluate_ocr(
            sample["reference_text"],
            result.text,
        )

        row["cer"] = metrics["cer"]
        row["wer"] = metrics["wer"]

    except Exception as error:
        row["ocr_status"] = "failed"
        row["ocr_error"] = str(error)

    return row


def print_summary(rows):
    """Print overall and category-wise experiment results."""

    print("\nENHANCEMENT EXPERIMENT SUMMARY")
    print("=" * 65)

    conditions = ["control"] + METHODS

    for condition in conditions:
        condition_rows = [
            row for row in rows
            if row["condition"] == condition
        ]

        successful_metrics = [
            row for row in condition_rows
            if row["cer"] != "" and row["wer"] != ""
        ]

        failures = sum(
            row["ocr_status"] != "success"
            or row["enhancement_status"] == "failed"
            for row in condition_rows
        )

        if successful_metrics:
            mean_cer = sum(
                float(row["cer"])
                for row in successful_metrics
            ) / len(successful_metrics)

            mean_wer = sum(
                float(row["wer"])
                for row in successful_metrics
            ) / len(successful_metrics)

            print(f"\n{condition.upper()}")
            print(f"Evaluated: {len(successful_metrics)}")
            print(f"Failures: {failures}")
            print(f"Mean sample CER: {mean_cer:.4%}")
            print(f"Mean sample WER: {mean_wer:.4%}")

        else:
            print(f"\n{condition.upper()}")
            print("No successful metric evaluations.")

    print("\nCATEGORY-WISE RESULTS")
    print("=" * 65)

    categories = sorted({
        row["category"] for row in rows
    })

    for category in categories:
        print(f"\nCategory: {category}")

        for condition in conditions:
            matching = [
                row for row in rows
                if row["category"] == category
                and row["condition"] == condition
                and row["cer"] != ""
                and row["wer"] != ""
            ]

            if not matching:
                continue

            mean_cer = sum(
                float(row["cer"]) for row in matching
            ) / len(matching)

            mean_wer = sum(
                float(row["wer"]) for row in matching
            ) / len(matching)

            print(
                f"  {condition:12s} "
                f"CER: {mean_cer:.4%} "
                f"WER: {mean_wer:.4%}"
            )


def main():
    """Run the complete OCR enhancement experiment."""

    print("Loading benchmark manifest...")

    samples = load_manifest()

    # Refuse to overwrite previous experiment output.
    if OUTPUT_ROOT.exists():
        raise FileExistsError(
            f"Experiment output already exists: {OUTPUT_ROOT}\n"
            "Move or rename the previous output before rerunning."
        )

    RESULTS_DIR.mkdir(parents=True)

    print(f"Loaded samples: {len(samples)}")

    engine = TesseractEngine()
    enhancer = ImageEnhancer()

    if not engine.is_available():
        raise RuntimeError("Tesseract OCR is unavailable.")

    rows = []

    total_evaluations = len(samples) * (1 + len(METHODS))
    completed = 0

    fieldnames = [
        "sample_id",
        "category",
        "condition",
        "image_path",
        "enhancement_status",
        "enhancement_error",
        "ocr_status",
        "recognized_text",
        "confidence",
        "cer",
        "wer",
        "ocr_error",
        "engine",
        "engine_version",
    ]

    # Exclusive creation prevents accidental CSV overwrites.
    with CSV_PATH.open(
        "x",
        newline="",
        encoding="utf-8-sig",
    ) as csv_file:

        writer = csv.DictWriter(
            csv_file,
            fieldnames=fieldnames,
        )

        writer.writeheader()

        for sample in samples:
            relative_path = Path(
                sample["degraded_image_path"]
            )

            degraded_path = PROJECT_ROOT / relative_path

            if not degraded_path.is_file():
                raise FileNotFoundError(
                    f"Degraded image missing: {degraded_path}"
                )

            # CONTROL: OCR the original degraded image.
            row = evaluate_image(
                engine=engine,
                sample=sample,
                condition="control",
                image_path=degraded_path,
                enhancement_status="not_applicable",
            )

            rows.append(row)
            writer.writerow(row)
            csv_file.flush()

            completed += 1

            print(
                f"[{completed}/{total_evaluations}] "
                f"{sample['sample_id']} - control"
            )

            # TEST EACH ENHANCEMENT METHOD.
            for method in METHODS:
                enhanced_path = (
                    OUTPUT_ROOT
                    / "enhanced_images"
                    / method
                    / sample["category"]
                    / f"{sample['sample_id']}_{method}.png"
                )

                try:
                    enhancer.enhance(
                        input_path=degraded_path,
                        output_path=enhanced_path,
                        method=method,
                    )

                    row = evaluate_image(
                        engine=engine,
                        sample=sample,
                        condition=method,
                        image_path=enhanced_path,
                        enhancement_status="success",
                    )

                except Exception as error:
                    row = {
                    "sample_id": sample["sample_id"],
                    "category": sample["category"],
                    "condition": method,
                    "image_path": str(enhanced_path),
                    "enhancement_status": "failed",
                    "enhancement_error": str(error),
                    "ocr_status": "not_run",
                    "recognized_text": "",
                    "confidence": "",
                    "cer": "",
                    "wer": "",
                    "ocr_error": "",
                    "engine": engine.engine_name,
                    "engine_version": "",
                }

                rows.append(row)
                writer.writerow(row)
                csv_file.flush()

                completed += 1

                print(
                    f"[{completed}/{total_evaluations}] "
                    f"{sample['sample_id']} - {method}"
                )

    print("\nExperiment completed.")
    print(f"Total evaluations: {len(rows)}")
    print(f"CSV saved: {CSV_PATH}")

    print_summary(rows)


if __name__ == "__main__":
    main()
