
import json
import random
from pathlib import Path

from PIL import (
    Image,
    ImageChops,
    ImageEnhance,
    ImageFilter,
)


# --------------------------------------------------
# 1. PROJECT PATHS AND CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

SOURCE_MANIFEST = (
    PROJECT_ROOT
    / "experiments"
    / "datasets"
    / "ocr_benchmark_v1"
    / "manifest.json"
)

OUTPUT_DATASET_DIR = (
    PROJECT_ROOT
    / "experiments"
    / "datasets"
    / "ocr_benchmark_v2"
)

OUTPUT_IMAGE_DIR = (
    PROJECT_ROOT
    / "data"
    / "experiments"
    / "ocr_benchmark_v2"
    / "degraded"
)

MANIFEST_PATH = OUTPUT_DATASET_DIR / "manifest.json"

RANDOM_SEED = 42


# --------------------------------------------------
# 2. DEGRADATION CONFIGURATION
# --------------------------------------------------

DEGRADATIONS = {
    "low_contrast": {
        "contrast_factor": 0.35
    },
    "gaussian_noise": {
        "noise_sigma": 18
    },
    "gaussian_blur": {
        "blur_radius": 1.2
    },
    "low_resolution": {
        "scale_factor": 0.35,
        "resampling": "LANCZOS"
    },
    "combined": {
        "contrast_factor": 0.45,
        "noise_sigma": 12,
        "blur_radius": 0.7,
        "scale_factor": 0.50
    }
}


# --------------------------------------------------
# 3. DEGRADATION FUNCTIONS
# --------------------------------------------------

def apply_low_contrast(image, settings):
    enhancer = ImageEnhance.Contrast(image)

    return enhancer.enhance(
        settings["contrast_factor"]
    )


def apply_gaussian_noise(image, settings):
    noise = Image.effect_noise(
        image.size,
        settings["noise_sigma"]
    ).convert("RGB")

    return ImageChops.add(
        image,
        noise,
        scale=1.0,
        offset=-128
    )


def apply_gaussian_blur(image, settings):
    return image.filter(
        ImageFilter.GaussianBlur(
            radius=settings["blur_radius"]
        )
    )


def apply_low_resolution(image, settings):
    width, height = image.size
    scale = settings["scale_factor"]

    reduced_size = (
        max(1, int(width * scale)),
        max(1, int(height * scale))
    )

    reduced = image.resize(
        reduced_size,
        Image.Resampling.LANCZOS
    )

    return reduced.resize(
        (width, height),
        Image.Resampling.LANCZOS
    )


def apply_combined(image, settings):
    image = apply_low_contrast(
        image,
        settings
    )

    image = apply_gaussian_noise(
        image,
        settings
    )

    image = apply_gaussian_blur(
        image,
        settings
    )

    image = apply_low_resolution(
        image,
        settings
    )

    return image


# --------------------------------------------------
# 4. DEGRADATION ROUTER
# --------------------------------------------------

def degrade_image(image, category, settings):

    if category == "low_contrast":
        return apply_low_contrast(image, settings)

    if category == "gaussian_noise":
        return apply_gaussian_noise(image, settings)

    if category == "gaussian_blur":
        return apply_gaussian_blur(image, settings)

    if category == "low_resolution":
        return apply_low_resolution(image, settings)

    if category == "combined":
        return apply_combined(image, settings)

    raise ValueError(
        f"Unsupported degradation category: {category}"
    )


# --------------------------------------------------
# 5. SOURCE DATASET VALIDATION
# --------------------------------------------------

def load_source_manifest():

    if not SOURCE_MANIFEST.is_file():
        raise FileNotFoundError(
            f"Source manifest not found: {SOURCE_MANIFEST}"
        )

    with SOURCE_MANIFEST.open(
        "r",
        encoding="utf-8"
    ) as file:

        manifest = json.load(file)

    samples = manifest.get("samples")

    if not isinstance(samples, list) or len(samples) != 25:
        raise ValueError(
            "Expected exactly 25 samples in the v1 manifest."
        )

    sample_ids = set()

    for sample in samples:

        sample_id = sample.get("sample_id")
        image_path = sample.get("image_path")
        reference_text = sample.get("reference_text")

        if not sample_id or sample_id in sample_ids:
            raise ValueError(
                "Missing or duplicate sample ID in source manifest."
            )

        sample_ids.add(sample_id)

        if not isinstance(reference_text, str) or not reference_text.strip():
            raise ValueError(
                f"Invalid reference text for {sample_id}."
            )

        source_path = PROJECT_ROOT / image_path

        if not source_path.is_file():
            raise FileNotFoundError(
                f"Source image missing: {source_path}"
            )

        with Image.open(source_path) as image:
            image.verify()

    return samples


# --------------------------------------------------
# 6. DATASET GENERATION
# --------------------------------------------------

def generate_dataset():

    print("\nSCRIBE AI - OCR BENCHMARK V2")
    print("----------------------------")

    # Refuse to overwrite any existing v2 output.
    if OUTPUT_DATASET_DIR.exists() or OUTPUT_IMAGE_DIR.exists():
        raise FileExistsError(
            "A Benchmark v2 output directory already exists.\n"
            "Refusing to overwrite existing experiment data."
        )

    # Validate all source samples before creating outputs.
    samples = load_source_manifest()

    random.seed(RANDOM_SEED)

    manifest = {
        "dataset_name": "SCRIBE AI OCR Benchmark",
        "dataset_version": "2.0",
        "dataset_type": "controlled_degradation",
        "source_dataset": "ocr_benchmark_v1",
        "random_seed": RANDOM_SEED,
        "total_source_samples": len(samples),
        "total_degraded_images": (
            len(samples) * len(DEGRADATIONS)
        ),
        "degradations": DEGRADATIONS,
        "samples": []
    }

    OUTPUT_DATASET_DIR.mkdir(
        parents=True,
        exist_ok=False
    )

    OUTPUT_IMAGE_DIR.mkdir(
        parents=True,
        exist_ok=False
    )

    generated_count = 0

    for category, settings in DEGRADATIONS.items():

        category_dir = OUTPUT_IMAGE_DIR / category

        category_dir.mkdir(
            parents=True,
            exist_ok=False
        )

        print(f"\nGenerating category: {category}")

        for sample in samples:

            sample_id = sample["sample_id"]

            source_path = (
                PROJECT_ROOT / sample["image_path"]
            )

            output_filename = (
                f"{sample_id}_{category}.png"
            )

            output_path = category_dir / output_filename

            with Image.open(source_path) as source_image:

                original = source_image.convert("RGB")

                degraded = degrade_image(
                    original,
                    category,
                    settings
                )

                # Preserve the original dimensions.
                if degraded.size != original.size:
                    raise ValueError(
                        f"Unexpected dimensions for {sample_id}."
                    )

                # Exclusive creation: never overwrite.
                with output_path.open("xb") as output_file:
                    degraded.save(
                        output_file,
                        format="PNG"
                    )

                width, height = degraded.size

            manifest["samples"].append({
                "sample_id": sample_id,
                "category": category,
                "source_image_path": str(
                    source_path.relative_to(PROJECT_ROOT)
                ),
                "degraded_image_filename": output_filename,
                "degraded_image_path": str(
                    output_path.relative_to(PROJECT_ROOT)
                ),
                "reference_text": sample["reference_text"],
                "width": width,
                "height": height,
                "settings": settings
            })

            generated_count += 1

        print(
            f"Generated {len(samples)} images."
        )

    # Save manifest only after image generation completes.
    with MANIFEST_PATH.open(
        "x",
        encoding="utf-8"
    ) as manifest_file:

        json.dump(
            manifest,
            manifest_file,
            indent=4,
            ensure_ascii=False
        )

    print("\nBenchmark v2 generation completed!")
    print(f"Source samples: {len(samples)}")
    print(f"Degraded images: {generated_count}")
    print(f"Categories: {len(DEGRADATIONS)}")
    print(f"Manifest: {MANIFEST_PATH}")
    print(f"Images: {OUTPUT_IMAGE_DIR}")


# --------------------------------------------------
# 7. PROGRAM ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":
    generate_dataset()
