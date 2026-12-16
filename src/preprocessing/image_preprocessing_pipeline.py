
from pathlib import Path

from src.preprocessing.image_analyzer import analyze_image
from src.preprocessing.orientation_analyzer import analyze_orientation
from src.preprocessing.image_normalizer import normalize_image


def preprocess_image(
    image_path: str | Path,
    output_path: str | Path
) -> dict:
    """
    Coordinate image analysis, orientation analysis,
    and image normalization.

    Original images are never modified.

    Pipeline stages:
    1. Analyze image properties.
    2. Analyze orientation metadata.
    3. Normalize image.
    4. Return structured stage results.

    Missing orientation metadata produces a partial result.
    Invalid orientation metadata stops processing.
    """

    source = Path(image_path)
    destination = Path(output_path)

    result = {
        "status": "failed",
        "file_path": str(source),
        "output_path": str(destination),
        "analysis": None,
        "orientation": None,
        "normalization": None,
        "warnings": [],
        "errors": []
    }

    # Step 1: Analyze image properties
    analysis = analyze_image(source)

    result["analysis"] = analysis

    if analysis["status"] != "success":
        result["errors"].append({
            "stage": "analysis",
            "errors": analysis["errors"]
        })
        return result

    # Step 2: Analyze orientation metadata
    orientation = analyze_orientation(source)

    result["orientation"] = orientation

    if orientation["status"] != "success":
        result["errors"].append({
            "stage": "orientation",
            "errors": orientation["errors"]
        })
        return result

    # Step 3: Handle invalid orientation metadata
    if orientation["orientation_status"] == "invalid_metadata":
        result["errors"].append({
            "stage": "orientation",
            "errors": [
                "Invalid orientation metadata requires manual review."
            ]
        })
        return result

    # Step 4: Record orientation uncertainty
    if orientation["orientation_status"] == "not_specified":
        result["warnings"].append(
            "Orientation metadata is missing. "
            "The actual image orientation is unknown."
        )

    # Step 5: Normalize image
    normalization = normalize_image(source, destination)

    result["normalization"] = normalization

    if normalization["status"] != "success":
        result["errors"].append({
            "stage": "normalization",
            "errors": normalization["errors"]
        })
        return result

    # Step 6: Determine final pipeline status
    if result["warnings"]:
        result["status"] = "partial"
    else:
        result["status"] = "success"

    return result
