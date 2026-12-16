
from pathlib import Path

from PIL import Image


# EXIF orientation tag: 274
ORIENTATION_MAP = {
    1: "normal",
    2: "mirrored_horizontal",
    3: "rotated_180",
    4: "mirrored_vertical",
    5: "transposed",
    6: "rotated_90_clockwise",
    7: "transversed",
    8: "rotated_270_clockwise",
}


def analyze_orientation(image_path):
    """
    Read image orientation metadata without modifying the image.

    EXIF orientation describes how an image should be displayed.
    Missing metadata does not mean the image is correctly oriented.
    """

    path = Path(image_path)

    if not path.exists():
        return {
            "status": "failed",
            "file_path": str(path),
            "errors": ["Image file does not exist."]
        }

    if not path.is_file():
        return {
            "status": "failed",
            "file_path": str(path),
            "errors": ["The supplied path is not a file."]
        }

    try:
        with Image.open(path) as image:

            width, height = image.size
            exif = image.getexif()

            orientation = exif.get(274)

            if orientation is None:
                orientation_status = "not_specified"
                orientation_name = None
                suggested_action = "undetermined"

            elif (
                not isinstance(orientation, int)
                or isinstance(orientation, bool)
                or orientation not in ORIENTATION_MAP
            ):
                orientation_status = "invalid_metadata"
                orientation_name = None
                suggested_action = "manual_review"

            else:
                orientation_name = ORIENTATION_MAP[orientation]

                if orientation == 1:
                    orientation_status = "normal"
                    suggested_action = "no_change"
                else:
                    orientation_status = "transformation_required"
                    suggested_action = orientation_name

            return {
                "status": "success",
                "file_path": str(path),
                "filename": path.name,
                "format": image.format,
                "width": width,
                "height": height,
                "aspect_ratio": round(width / height, 4),
                "exif_orientation": orientation,
                "orientation_name": orientation_name,
                "orientation_status": orientation_status,
                "suggested_action": suggested_action,
                "errors": []
            }

    except (OSError, ValueError) as error:
        return {
            "status": "failed",
            "file_path": str(path),
            "errors": [str(error)]
        }
