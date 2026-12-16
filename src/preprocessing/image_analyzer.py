
from pathlib import Path

from PIL import Image, ImageStat


def analyze_image(image_path, max_analysis_dimension=512):
    """
    Analyze image properties without modifying the original file.

    Returns a dictionary containing image metadata and
    approximate pixel statistics.
    """

    if (
        not isinstance(max_analysis_dimension, int)
        or isinstance(max_analysis_dimension, bool)
        or max_analysis_dimension <= 0
    ):
        raise ValueError(
            "max_analysis_dimension must be a positive integer."
        )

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
        file_size = path.stat().st_size

        with Image.open(path) as image:

            image_format = image.format
            width, height = image.size
            original_mode = image.mode
            frame_count = getattr(image, "n_frames", 1)

            has_transparency = (
                original_mode in ("RGBA", "LA")
                or "transparency" in image.info
            )

            # Create a temporary grayscale copy for analysis.
            grayscale = image.convert("L")

            # Reduce the sample size to control memory usage.
            grayscale.thumbnail(
                (max_analysis_dimension, max_analysis_dimension)
            )

            sample_width, sample_height = grayscale.size

            statistics = ImageStat.Stat(grayscale)

            histogram = grayscale.histogram()
            total_pixels = sum(histogram)

            if total_pixels == 0:
                raise ValueError("Image contains no analyzable pixels.")

            dark_pixels = sum(histogram[:128])
            light_pixels = sum(histogram[200:])

            brightness = statistics.mean[0]
            contrast = statistics.stddev[0]

            return {
                "status": "success",
                "file_path": str(path),
                "filename": path.name,
                "file_size_bytes": file_size,
                "format": image_format,
                "width": width,
                "height": height,
                "aspect_ratio": round(width / height, 4),
                "megapixels": round(
                    (width * height) / 1_000_000, 3
                ),
                "color_mode": original_mode,
                "has_transparency": has_transparency,
                "frame_count": frame_count,
                "sample_width": sample_width,
                "sample_height": sample_height,
                "brightness_mean": round(brightness, 2),
                "contrast_stddev": round(contrast, 2),
                "dark_pixel_ratio": round(
                    dark_pixels / total_pixels, 4
                ),
                "light_pixel_ratio": round(
                    light_pixels / total_pixels, 4
                ),
                "errors": []
            }

    except (
        OSError,
        ValueError,
        Image.DecompressionBombError
    ) as error:

        return {
            "status": "failed",
            "file_path": str(path),
            "errors": [str(error)]
        }
