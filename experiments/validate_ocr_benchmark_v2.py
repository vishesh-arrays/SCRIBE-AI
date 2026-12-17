import json
from collections import defaultdict
from pathlib import Path

from PIL import Image, ImageChops, ImageStat


PROJECT_ROOT = Path(__file__).resolve().parent.parent

MANIFEST_PATH = (
    PROJECT_ROOT
    / "experiments"
    / "datasets"
    / "ocr_benchmark_v2"
    / "manifest.json"
)


def validate_dataset():

    with MANIFEST_PATH.open("r", encoding="utf-8") as file:
        manifest = json.load(file)

    samples = manifest["samples"]

    valid_images = 0
    dimension_matches = 0
    changed_images = 0
    failures = []

    category_metrics = defaultdict(list)

    for sample in samples:

        sample_id = sample["sample_id"]
        category = sample["category"]

        source_path = PROJECT_ROOT / sample["source_image_path"]
        degraded_path = PROJECT_ROOT / sample["degraded_image_path"]

        try:
            # Verify that both images can be decoded.
            with Image.open(source_path) as source:
                source.verify()

            with Image.open(degraded_path) as degraded:
                degraded.verify()

            valid_images += 1

            # Reopen images for comparison.
            with Image.open(source_path) as source:
                original = source.convert("RGB")

            with Image.open(degraded_path) as degraded:
                processed = degraded.convert("RGB")

            # Check dimensions.
            if original.size == processed.size:
                dimension_matches += 1
            else:
                failures.append(
                    f"{sample_id}/{category}: dimension mismatch"
                )
                continue

            # Check that degradation actually changed pixels.
            difference = ImageChops.difference(
                original,
                processed
            )

            if difference.getbbox() is not None:
                changed_images += 1
            else:
                failures.append(
                    f"{sample_id}/{category}: image unchanged"
                )

            # Measure degraded image brightness and contrast.
            grayscale = processed.convert("L")
            statistics = ImageStat.Stat(grayscale)

            category_metrics[category].append({
                "brightness": statistics.mean[0],
                "contrast": statistics.stddev[0]
            })

        except Exception as error:
            failures.append(
                f"{sample_id}/{category}: {error}"
            )

    print("\nBENCHMARK V2 VALIDATION")
    print("-----------------------")

    print(f"Manifest samples: {len(samples)}")
    print(f"Valid images: {valid_images}")
    print(f"Matching dimensions: {dimension_matches}")
    print(f"Images with changed pixels: {changed_images}")
    print(f"Failures: {len(failures)}")

    print("\nCATEGORY IMAGE STATISTICS")
    print("-------------------------")

    for category, records in sorted(category_metrics.items()):

        average_brightness = sum(
            item["brightness"] for item in records
        ) / len(records)

        average_contrast = sum(
            item["contrast"] for item in records
        ) / len(records)

        print(f"\n{category}")
        print(f"  Samples: {len(records)}")
        print(f"  Mean brightness: {average_brightness:.2f}")
        print(f"  Mean contrast: {average_contrast:.2f}")

    if failures:
        print("\nVALIDATION FAILURES")

        for failure in failures:
            print(f"- {failure}")

    if (
        len(samples) != 125
        or valid_images != 125
        or dimension_matches != 125
        or changed_images != 125
        or failures
    ):
        raise RuntimeError(
            "Benchmark v2 validation failed."
        )

    print("\nAll structural validation checks passed!")


if __name__ == "__main__":
    validate_dataset()