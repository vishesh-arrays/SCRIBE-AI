
import tempfile
import unittest

from pathlib import Path
from PIL import Image

from src.preprocessing.image_normalizer import normalize_image


class TestImageNormalizer(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.temp_path = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def create_image(self, filename, mode="RGB", color="white"):
        image_path = self.temp_path / filename

        image = Image.new(mode, (800, 600), color)
        image.save(image_path)

        return image_path

    def test_normalize_rgb_image(self):
        source = self.create_image("source.png")
        output = self.temp_path / "normalized.png"

        result = normalize_image(source, output)

        self.assertEqual(result["status"], "success")
        self.assertTrue(output.exists())
        self.assertEqual(result["output_format"], "PNG")

    def test_normalize_jpeg_to_png(self):
        source = self.create_image("source.jpg")
        output = self.temp_path / "normalized.png"

        result = normalize_image(source, output)

        self.assertEqual(result["status"], "success")

        with Image.open(output) as image:
            self.assertEqual(image.format, "PNG")

    def test_correct_exif_orientation(self):
        source = self.temp_path / "rotated.jpg"
        output = self.temp_path / "normalized.png"

        image = Image.new("RGB", (800, 600), "white")

        exif = Image.Exif()
        exif[274] = 6

        image.save(source, exif=exif)

        result = normalize_image(source, output)

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["normalized_width"], 600)
        self.assertEqual(result["normalized_height"], 800)


    def test_all_exif_orientations(self):
        expected_dimensions = {
            1: (800, 600),
            2: (800, 600),
            3: (800, 600),
            4: (800, 600),
            5: (600, 800),
            6: (600, 800),
            7: (600, 800),
            8: (600, 800),
        }

        for orientation, expected_size in expected_dimensions.items():
            with self.subTest(orientation=orientation):
                source = self.temp_path / f"orientation_{orientation}.jpg"
                output = self.temp_path / f"normalized_{orientation}.png"

                image = Image.new("RGB", (800, 600), "white")

                exif = Image.Exif()
                exif[274] = orientation

                image.save(source, exif=exif)

                result = normalize_image(source, output)

                self.assertEqual(
                    result["status"],
                    "success",
                    msg=f"Failed for EXIF orientation {orientation}"
                )

                with Image.open(output) as normalized:
                    self.assertEqual(
                        normalized.size,
                        expected_size
                    )

                    # The orientation should already be applied.
                    self.assertIsNone(normalized.getexif().get(274))

    def test_missing_exif_does_not_guess_orientation(self):
        source = self.create_image("no_exif.png")
        output = self.temp_path / "normalized.png"

        result = normalize_image(source, output)

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["normalized_width"], 800)
        self.assertEqual(result["normalized_height"], 600)

    def test_grayscale_converts_to_rgb(self):
        source = self.create_image(
            "gray.png",
            mode="L",
            color=180
        )

        output = self.temp_path / "normalized.png"

        result = normalize_image(source, output)

        self.assertEqual(result["status"], "success")

        with Image.open(output) as image:
            self.assertEqual(image.mode, "RGB")

    def test_transparency_is_preserved(self):
        source = self.create_image(
            "transparent.png",
            mode="RGBA",
            color=(255, 255, 255, 0)
        )

        output = self.temp_path / "normalized.png"

        result = normalize_image(source, output)

        self.assertEqual(result["status"], "success")

        with Image.open(output) as image:
            self.assertEqual(image.mode, "RGBA")
            self.assertEqual(image.getpixel((0, 0))[3], 0)

    def test_missing_source_file(self):
        output = self.temp_path / "normalized.png"

        result = normalize_image(
            self.temp_path / "missing.png",
            output
        )

        self.assertEqual(result["status"], "failed")

    def test_corrupted_source_file(self):
        source = self.temp_path / "broken.png"
        source.write_bytes(b"not a real image")

        output = self.temp_path / "normalized.png"

        result = normalize_image(source, output)

        self.assertEqual(result["status"], "failed")

    def test_existing_output_is_not_overwritten(self):
        source = self.create_image("source.png")
        output = self.temp_path / "existing.png"

        output.write_bytes(b"existing content")
        original_bytes = output.read_bytes()

        result = normalize_image(source, output)

        self.assertEqual(result["status"], "failed")
        self.assertEqual(output.read_bytes(), original_bytes)

    def test_same_input_and_output_path_is_rejected(self):
        source = self.create_image("source.png")

        result = normalize_image(source, source)

        self.assertEqual(result["status"], "failed")

    def test_missing_output_directory(self):
        source = self.create_image("source.png")
        output = self.temp_path / "missing" / "normalized.png"

        result = normalize_image(source, output)

        self.assertEqual(result["status"], "failed")

    def test_animated_image_is_rejected(self):
        source = self.temp_path / "animated.gif"
        output = self.temp_path / "normalized.png"

        first = Image.new("RGB", (100, 100), "white")
        second = Image.new("RGB", (100, 100), "black")

        first.save(
            source,
            save_all=True,
            append_images=[second],
            duration=100,
            loop=0
        )

        result = normalize_image(source, output)

        self.assertEqual(result["status"], "failed")

    def test_original_image_is_not_modified(self):
        source = self.create_image("original.jpg")
        output = self.temp_path / "normalized.png"

        original_bytes = source.read_bytes()

        normalize_image(source, output)

        self.assertEqual(source.read_bytes(), original_bytes)


if __name__ == "__main__":
    unittest.main()
