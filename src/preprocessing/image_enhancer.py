
"""Experimental image enhancement utilities for OCR."""

from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter


class ImageEnhancementError(Exception):
    """Raised when image enhancement fails."""


class ImageEnhancer:
    """Apply controlled image enhancements without modifying source images."""

    SUPPORTED_METHODS = {
        "contrast",
        "denoise",
        "sharpen",
        "upscale",
    }

    def enhance(
        self,
        input_path: str | Path,
        output_path: str | Path,
        method: str,
    ) -> Path:
        """
        Enhance an image and save the result separately.

        Args:
            input_path: Source image path.
            output_path: Destination image path.
            method: Enhancement method.

        Returns:
            Path to the enhanced image.
        """

        source = Path(input_path)
        destination = Path(output_path)

        if not isinstance(method, str):
            raise ImageEnhancementError("Method must be a string.")

        method = method.lower().strip()

        if method not in self.SUPPORTED_METHODS:
            raise ImageEnhancementError(
                f"Unsupported method: {method}"
            )

        if not source.is_file():
            raise ImageEnhancementError(
                f"Input image does not exist: {source}"
            )

        if source.resolve() == destination.resolve():
            raise ImageEnhancementError(
                "Input and output paths must be different."
            )

        if destination.exists():
            raise ImageEnhancementError(
                f"Output already exists: {destination}"
            )

        try:
            with Image.open(source) as original:
                if getattr(original, "is_animated", False):
                    raise ImageEnhancementError(
                        "Animated images are not supported."
                    )

                image = original.convert("RGB")

            if method == "contrast":
                image = ImageEnhance.Contrast(image).enhance(1.5)

            elif method == "denoise":
                image = image.filter(
                    ImageFilter.MedianFilter(size=3)
                )

            elif method == "sharpen":
                image = image.filter(
                    ImageFilter.UnsharpMask(
                        radius=2,
                        percent=150,
                        threshold=3,
                    )
                )

            elif method == "upscale":
                width, height = image.size

                image = image.resize(
                    (width * 2, height * 2),
                    Image.Resampling.LANCZOS,
                )

            destination.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            image.save(destination, format="PNG")

            return destination

        except ImageEnhancementError:
            raise

        except Exception as exc:
            raise ImageEnhancementError(
                f"Image enhancement failed: {exc}"
            ) from exc
