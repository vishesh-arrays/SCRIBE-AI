
import tempfile
import unittest

from pathlib import Path
from PIL import Image

from src.preprocessing.orientation_analyzer import analyze_orientation


class TestOrientationAnalyzer(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.temp_path = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def create_jpeg(self, filename, orientation=None):
        image_path = self.temp_path / filename

        image = Image.new("RGB", (800, 600), "white")

        if orientation is not None:
            exif = Image.Exif()
            exif[274] = orientation
            image.save(image_path, exif=exif)
        else:
            image.save(image_path)

        return image_path

    def test_normal_orientation(self):
        image_path = self.create_jpeg("normal.jpg", 1)

        result = analyze_orientation(image_path)

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["orientation_status"], "normal")
        self.assertEqual(result["suggested_action"], "no_change")

    def test_rotated_90_clockwise(self):
        image_path = self.create_jpeg("rotated.jpg", 6)

        result = analyze_orientation(image_path)

        self.assertEqual(
            result["orientation_name"],
            "rotated_90_clockwise"
        )

        self.assertEqual(
            result["orientation_status"],
            "transformation_required"
        )

    def test_rotated_180(self):
        image_path = self.create_jpeg("upside_down.jpg", 3)

        result = analyze_orientation(image_path)

        self.assertEqual(
            result["orientation_name"],
            "rotated_180"
        )

    def test_rotated_270_clockwise(self):
        image_path = self.create_jpeg("rotated_270.jpg", 8)

        result = analyze_orientation(image_path)

        self.assertEqual(
            result["orientation_name"],
            "rotated_270_clockwise"
        )

    def test_mirrored_orientation(self):
        image_path = self.create_jpeg("mirrored.jpg", 2)

        result = analyze_orientation(image_path)

        self.assertEqual(
            result["orientation_name"],
            "mirrored_horizontal"
        )

    def test_missing_orientation_metadata(self):
        image_path = self.create_jpeg("no_metadata.jpg")

        result = analyze_orientation(image_path)

        self.assertEqual(
    result["suggested_action"],
    "undetermined"
)

        self.assertEqual(
            result["suggested_action"],
            "undetermined"
        )

    def test_invalid_orientation_metadata(self):
        image_path = self.create_jpeg("invalid.jpg", 9)

        result = analyze_orientation(image_path)

        self.assertEqual(
            result["orientation_status"],
            "invalid_metadata"
        )

        self.assertEqual(
            result["suggested_action"],
            "manual_review"
        )

    def test_landscape_image_is_not_assumed_rotated(self):
        image_path = self.create_jpeg("landscape.jpg")

        result = analyze_orientation(image_path)

        self.assertEqual(result["width"], 800)
        self.assertEqual(result["height"], 600)
        self.assertEqual(
            result["orientation_status"],
            "not_specified"
        )

    def test_missing_file(self):
        result = analyze_orientation(
            self.temp_path / "missing.jpg"
        )

        self.assertEqual(result["status"], "failed")

    def test_original_image_is_not_modified(self):
        image_path = self.create_jpeg("original.jpg", 6)

        original_bytes = image_path.read_bytes()

        analyze_orientation(image_path)

        self.assertEqual(
            image_path.read_bytes(),
            original_bytes
        )


if __name__ == "__main__":
    unittest.main()
