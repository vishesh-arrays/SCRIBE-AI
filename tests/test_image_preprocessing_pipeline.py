
import tempfile
import unittest

from pathlib import Path
from PIL import Image

from src.preprocessing.image_preprocessing_pipeline import (
    preprocess_image
)


class TestImagePreprocessingPipeline(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.temp_path = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def create_image(self, filename, orientation=None):
        image_path = self.temp_path / filename

        image = Image.new("RGB", (800, 600), "white")

        if orientation is not None:
            exif = Image.Exif()
            exif[274] = orientation
            image.save(image_path, exif=exif)
        else:
            image.save(image_path)

        return image_path

    def test_successful_preprocessing(self):
        source = self.create_image("sample.jpg", orientation=1)
        output = self.temp_path / "normalized.png"

        result = preprocess_image(source, output)

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["analysis"]["status"], "success")
        self.assertEqual(result["orientation"]["status"], "success")
        self.assertEqual(result["normalization"]["status"], "success")
        self.assertTrue(output.exists())

    def test_jpeg_preprocessing(self):
        source = self.create_image("sample.jpg", orientation=1)
        output = self.temp_path / "normalized.png"

        result = preprocess_image(source, output)

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["normalization"]["output_format"], "PNG")

    def test_exif_orientation_is_corrected(self):
        source = self.create_image("rotated.jpg", orientation=6)
        output = self.temp_path / "normalized.png"

        result = preprocess_image(source, output)

        self.assertEqual(result["status"], "success")
        self.assertEqual(
            result["normalization"]["normalized_width"],
            600
        )
        self.assertEqual(
            result["normalization"]["normalized_height"],
            800
        )

    def test_missing_orientation_metadata_produces_warning(self):
        source = self.create_image("no_exif.jpg")
        output = self.temp_path / "normalized.png"

        result = preprocess_image(source, output)

        self.assertEqual(result["status"], "partial")
        self.assertTrue(result["warnings"])
        self.assertEqual(result["normalization"]["status"], "success")

    def test_invalid_orientation_metadata_stops_pipeline(self):
        source = self.create_image("invalid.jpg", orientation=9)
        output = self.temp_path / "normalized.png"

        result = preprocess_image(source, output)

        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["orientation"]["status"], "success")
        self.assertEqual(result["orientation"]["orientation_status"],
                         "invalid_metadata")
        self.assertIsNone(result["normalization"])
        self.assertFalse(output.exists())

    def test_missing_source_image(self):
        source = self.temp_path / "missing.jpg"
        output = self.temp_path / "normalized.png"

        result = preprocess_image(source, output)

        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["analysis"]["status"], "failed")
        self.assertIsNone(result["orientation"])
        self.assertIsNone(result["normalization"])

    def test_corrupted_image(self):
        source = self.temp_path / "broken.jpg"
        source.write_bytes(b"not a real image")

        output = self.temp_path / "normalized.png"

        result = preprocess_image(source, output)

        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["analysis"]["status"], "failed")
        self.assertFalse(output.exists())

    def test_normalization_failure_is_reported(self):
        source = self.create_image("sample.jpg")

        # The destination directory does not exist.
        output = self.temp_path / "missing" / "normalized.png"

        result = preprocess_image(source, output)

        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["analysis"]["status"], "success")
        self.assertEqual(result["orientation"]["status"], "success")
        self.assertEqual(result["normalization"]["status"], "failed")

    def test_original_image_is_not_modified(self):
        source = self.create_image("original.jpg", orientation=6)
        output = self.temp_path / "normalized.png"

        original_bytes = source.read_bytes()

        preprocess_image(source, output)

        self.assertEqual(source.read_bytes(), original_bytes)

    def test_existing_output_is_not_overwritten(self):
        source = self.create_image("sample.jpg")
        output = self.temp_path / "normalized.png"

        output.write_bytes(b"existing content")
        original_bytes = output.read_bytes()

        result = preprocess_image(source, output)

        self.assertEqual(result["status"], "failed")
        self.assertEqual(output.read_bytes(), original_bytes)

    def test_stage_results_are_preserved(self):
        source = self.create_image("sample.jpg")
        output = self.temp_path / "normalized.png"

        result = preprocess_image(source, output)

        self.assertIn("analysis", result)
        self.assertIn("orientation", result)
        self.assertIn("normalization", result)
        self.assertIn("warnings", result)
        self.assertIn("errors", result)


if __name__ == "__main__":
    unittest.main()
