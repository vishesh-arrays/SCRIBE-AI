
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch, PropertyMock

from PIL import Image

from src.ocr.tesseract_engine import TesseractEngine
from src.ocr.ocr_result import OCRResult


class TestTesseractEngine(unittest.TestCase):

    def setUp(self):
        self.engine = TesseractEngine()

    def create_test_image(self, directory):
        image_path = Path(directory) / "sample.png"

        image = Image.new("RGB", (200, 100), "white")
        image.save(image_path)

        return image_path

    def test_engine_name(self):
        self.assertEqual(self.engine.engine_name, "tesseract")

    @patch("src.ocr.tesseract_engine.pytesseract.get_tesseract_version")
    def test_engine_is_available(self, mock_version):
        mock_version.return_value = "5.5.3"

        self.assertTrue(self.engine.is_available())

    @patch("src.ocr.tesseract_engine.pytesseract.get_tesseract_version")
    def test_engine_is_unavailable(self, mock_version):
        import pytesseract

        mock_version.side_effect = pytesseract.TesseractNotFoundError()

        self.assertFalse(self.engine.is_available())

    def test_missing_image(self):
        result = self.engine.recognize("missing.png")

        self.assertEqual(result.status, "failed")
        self.assertTrue(result.errors)

    @patch.object(TesseractEngine, "is_available", return_value=False)
    def test_tesseract_unavailable(self, mock_available):
        with tempfile.TemporaryDirectory() as directory:
            image_path = self.create_test_image(directory)

            result = self.engine.recognize(image_path)

        self.assertEqual(result.status, "failed")
        self.assertIn(
            "Tesseract OCR is not available.",
            result.errors
        )

    @patch.object(
        TesseractEngine,
        "engine_version",
        new_callable=PropertyMock,
        return_value="5.5.3"
    )
    @patch.object(TesseractEngine, "is_available", return_value=True)
    @patch("src.ocr.tesseract_engine.pytesseract.image_to_string")
    @patch("src.ocr.tesseract_engine.pytesseract.image_to_data")
    def test_successful_recognition(
        self,
        mock_data,
        mock_text,
        mock_available,
        mock_version
    ):
        mock_text.return_value = "Hello world"

        mock_data.return_value = {
            "text": ["Hello", "world", ""],
            "conf": ["95", "85", "-1"],
            "left": [10, 70, 0],
            "top": [20, 20, 0],
            "width": [50, 60, 0],
            "height": [25, 25, 0]
        }

        with tempfile.TemporaryDirectory() as directory:
            image_path = self.create_test_image(directory)

            result = self.engine.recognize(image_path)

        self.assertIsInstance(result, OCRResult)
        self.assertEqual(result.status, "success")
        self.assertEqual(result.text, "Hello world")
        self.assertEqual(len(result.words), 2)
        self.assertEqual(result.confidence, 90.0)
        self.assertEqual(
            result.words[0].bounding_box,
            (10, 20, 50, 25)
        )

    @patch.object(TesseractEngine, "is_available", return_value=True)
    @patch("src.ocr.tesseract_engine.pytesseract.image_to_string")
    @patch("src.ocr.tesseract_engine.pytesseract.image_to_data")
    def test_no_recognized_text(
        self,
        mock_data,
        mock_text,
        mock_available
    ):
        mock_text.return_value = "   "

        mock_data.return_value = {
            "text": [],
            "conf": [],
            "left": [],
            "top": [],
            "width": [],
            "height": []
        }

        with tempfile.TemporaryDirectory() as directory:
            image_path = self.create_test_image(directory)

            result = self.engine.recognize(image_path)

        self.assertEqual(result.status, "failed")
        self.assertIn("No text was recognized.", result.errors)

    def test_corrupted_image(self):
        with tempfile.TemporaryDirectory() as directory:
            image_path = Path(directory) / "corrupted.png"
            image_path.write_bytes(b"not a real image")

            result = self.engine.recognize(image_path)

        self.assertEqual(result.status, "failed")
        self.assertTrue(result.errors)


if __name__ == "__main__":
    unittest.main()
