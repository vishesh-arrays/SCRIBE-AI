
import tempfile
import unittest

from pathlib import Path
from PIL import Image

from src.preprocessing.image_analyzer import analyze_image


class TestImageAnalyzer(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.temp_path = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def create_image(self, filename, mode="RGB", color="white"):
        image_path = self.temp_path / filename

        image = Image.new(
            mode,
            (800, 600),
            color
        )

        image.save(image_path)

        return image_path

    def test_analyze_png_image(self):
        image_path = self.create_image("sample.png")

        result = analyze_image(image_path)

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["format"], "PNG")
        self.assertEqual(result["width"], 800)
        self.assertEqual(result["height"], 600)

    def test_analyze_jpeg_image(self):
        image_path = self.create_image("sample.jpg")

        result = analyze_image(image_path)

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["format"], "JPEG")

    def test_aspect_ratio(self):
        image_path = self.create_image("ratio.png")

        result = analyze_image(image_path)

        self.assertEqual(result["aspect_ratio"], 1.3333)

    def test_analysis_sample_is_reduced(self):
        image_path = self.create_image("large.png")

        result = analyze_image(
            image_path,
            max_analysis_dimension=256
        )

        self.assertLessEqual(result["sample_width"], 256)
        self.assertLessEqual(result["sample_height"], 256)

    def test_grayscale_image(self):
        image_path = self.create_image(
            "gray.png",
            mode="L",
            color=180
        )

        result = analyze_image(image_path)

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["color_mode"], "L")

    def test_transparent_image(self):
        image_path = self.create_image(
            "transparent.png",
            mode="RGBA",
            color=(255, 255, 255, 0)
        )

        result = analyze_image(image_path)

        self.assertTrue(result["has_transparency"])

    def test_missing_file(self):
        result = analyze_image(
            self.temp_path / "missing.png"
        )

        self.assertEqual(result["status"], "failed")

    def test_corrupted_image(self):
        image_path = self.temp_path / "broken.png"
        image_path.write_bytes(b"not a real image")

        result = analyze_image(image_path)

        self.assertEqual(result["status"], "failed")

    def test_invalid_analysis_dimension(self):
        image_path = self.create_image("valid.png")

        with self.assertRaises(ValueError):
            analyze_image(image_path, 0)

    def test_original_image_is_not_modified(self):
        image_path = self.create_image("original.png")

        original_bytes = image_path.read_bytes()

        analyze_image(image_path)

        updated_bytes = image_path.read_bytes()

        self.assertEqual(original_bytes, updated_bytes)


if __name__ == "__main__":
    unittest.main()
