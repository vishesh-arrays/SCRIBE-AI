
from pathlib import Path

from PIL import Image, ImageOps


def normalize_image(image_path: str | Path, output_path: str | Path) -> dict:
    """
    Normalize an image for future OCR processing.

    Operations:
    1. Validate source and destination paths.
    2. Reject animated images.
    3. Apply EXIF orientation correction.
    4. Convert image to RGB or RGBA.
    5. Save as PNG.

    The original image is never modified.
    Existing output files are never overwritten.
    """

    source = Path(image_path)
    destination = Path(output_path)

    result = {
        "status": "failed",
        "file_path": str(source),
        "output_path": str(destination),
        "errors": []
    }

    # Step 1: Validate source
    if not source.exists():
        result["errors"].append("Source image does not exist.")
        return result

    if not source.is_file():
        result["errors"].append("Source path is not a file.")
        return result

    # Step 2: Validate destination
    if source.resolve() == destination.resolve():
        result["errors"].append(
            "Source and destination paths must be different."
        )
        return result

    if not destination.parent.is_dir():
        result["errors"].append(
            "Output directory does not exist."
        )
        return result

    if destination.exists():
        result["errors"].append(
            "Output file already exists. Overwriting is not allowed."
        )
        return result

    output_created = False

    try:
        # Step 3: Open and inspect image
        with Image.open(source) as image:

            if getattr(image, "n_frames", 1) != 1:
                result["errors"].append(
                    "Animated images are not supported."
                )
                return result

            image.load()

            original_width, original_height = image.size

            # Step 4: Correct EXIF orientation
            oriented = ImageOps.exif_transpose(image)

            # Step 5: Determine whether transparency exists
            has_alpha = (
                "A" in oriented.getbands()
                or "transparency" in oriented.info
            )

            # Step 6: Standardize colour mode
            target_mode = "RGBA" if has_alpha else "RGB"

            normalized = oriented.convert(target_mode)

            normalized_width, normalized_height = normalized.size

            # Step 7: Save without overwriting existing files
            with destination.open("xb") as output_file:
                output_created = True
                normalized.save(output_file, format="PNG")

        # Step 8: Return successful result
        return {
            "status": "success",
            "file_path": str(source),
            "output_path": str(destination),
            "original_width": original_width,
            "original_height": original_height,
            "normalized_width": normalized_width,
            "normalized_height": normalized_height,
            "original_mode": image.mode,
            "normalized_mode": target_mode,
            "output_format": "PNG",
            "errors": []
        }

    except (
        OSError,
        ValueError,
        Image.DecompressionBombError
    ) as error:

        # Remove an incomplete output created by this operation.
        if output_created:
            try:
                destination.unlink(missing_ok=True)
            except OSError:
                pass

        result["errors"].append(str(error))
        return result
