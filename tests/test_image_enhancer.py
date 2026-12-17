
from pathlib import Path

import pytest
from PIL import Image

from src.preprocessing.image_enhancer import (
    ImageEnhancer,
    ImageEnhancementError,
)


@pytest.fixture
def enhancer():
    return ImageEnhancer()


@pytest.fixture
def sample_image(tmp_path):
    image_path = tmp_path / "sample.png"

    image = Image.new("RGB", (100, 80), "white")

    # Add a simple dark region to make image transformations testable.
    for x in range(20, 80):
        for y in range(25, 55):
            image.putpixel((x, y), (0, 0, 0))

    image.save(image_path)

    return image_path


@pytest.mark.parametrize(
    "method",
    ["contrast", "denoise", "sharpen", "upscale"],
)
def test_enhancement_creates_output(
    enhancer, sample_image, tmp_path, method
):
    output = tmp_path / f"{method}.png"

    result = enhancer.enhance(
        sample_image,
        output,
        method,
    )

    assert result == output
    assert output.is_file()

    with Image.open(output) as image:
        assert image.format == "PNG"


def test_upscale_doubles_dimensions(
    enhancer, sample_image, tmp_path
):
    output = tmp_path / "upscaled.png"

    enhancer.enhance(
        sample_image,
        output,
        "upscale",
    )

    with Image.open(output) as image:
        assert image.size == (200, 160)


def test_original_image_remains_unchanged(
    enhancer, sample_image, tmp_path
):
    original_bytes = sample_image.read_bytes()
    output = tmp_path / "enhanced.png"

    enhancer.enhance(
        sample_image,
        output,
        "contrast",
    )

    assert sample_image.read_bytes() == original_bytes


def test_missing_input_file_raises_error(
    enhancer, tmp_path
):
    missing = tmp_path / "missing.png"
    output = tmp_path / "output.png"

    with pytest.raises(ImageEnhancementError):
        enhancer.enhance(missing, output, "contrast")


def test_invalid_method_raises_error(
    enhancer, sample_image, tmp_path
):
    output = tmp_path / "output.png"

    with pytest.raises(ImageEnhancementError):
        enhancer.enhance(
            sample_image,
            output,
            "invalid_method",
        )


def test_existing_output_is_not_overwritten(
    enhancer, sample_image, tmp_path
):
    output = tmp_path / "existing.png"
    output.write_text("preserve this file")

    with pytest.raises(ImageEnhancementError):
        enhancer.enhance(
            sample_image,
            output,
            "contrast",
        )

    assert output.read_text() == "preserve this file"


def test_same_input_and_output_path_is_rejected(
    enhancer, sample_image
):
    with pytest.raises(ImageEnhancementError):
        enhancer.enhance(
            sample_image,
            sample_image,
            "contrast",
        )


def test_invalid_method_type_is_rejected(
    enhancer, sample_image, tmp_path
):
    with pytest.raises(ImageEnhancementError):
        enhancer.enhance(
            sample_image,
            tmp_path / "output.png",
            None,
        )
