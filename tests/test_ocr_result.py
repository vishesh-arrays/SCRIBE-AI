
import unittest

from src.ocr.ocr_result import OCRResult, OCRWord


class TestOCRWord(unittest.TestCase):

    def test_valid_word(self):
        word = OCRWord(
            text="Hello",
            confidence=95.5,
            bounding_box=(10, 20, 50, 25)
        )

        self.assertEqual(word.text, "Hello")
        self.assertEqual(word.confidence, 95.5)

    def test_word_without_confidence(self):
        word = OCRWord(text="Hello")

        self.assertIsNone(word.confidence)

    def test_word_to_dict(self):
        word = OCRWord(
            text="Hello",
            confidence=95.5,
            bounding_box=(10, 20, 50, 25)
        )

        result = word.to_dict()

        self.assertEqual(result["text"], "Hello")
        self.assertEqual(result["confidence"], 95.5)


class TestOCRResult(unittest.TestCase):

    def test_successful_result(self):
        result = OCRResult(
            status="success",
            text="Hello world",
            engine_name="tesseract",
            engine_version="5.5.3",
            confidence=95.0
        )

        self.assertEqual(result.status, "success")
        self.assertEqual(result.text, "Hello world")

    def test_failed_result_requires_error(self):
        with self.assertRaises(ValueError):
            OCRResult(
                status="failed",
                text="",
                engine_name="tesseract"
            )

    def test_invalid_status(self):
        with self.assertRaises(ValueError):
            OCRResult(
                status="unknown",
                text="Hello",
                engine_name="tesseract"
            )

    def test_invalid_confidence(self):
        with self.assertRaises(ValueError):
            OCRResult(
                status="success",
                text="Hello",
                engine_name="tesseract",
                confidence=150
            )

    def test_empty_engine_name(self):
        with self.assertRaises(ValueError):
            OCRResult(
                status="success",
                text="Hello",
                engine_name=" "
            )

    def test_result_to_dict(self):
        word = OCRWord(
            text="Hello",
            confidence=98.0,
            bounding_box=(10, 20, 50, 25)
        )

        result = OCRResult(
            status="success",
            text="Hello",
            engine_name="tesseract",
            engine_version="5.5.3",
            confidence=98.0,
            words=[word]
        )

        data = result.to_dict()

        self.assertEqual(data["engine"]["name"], "tesseract")
        self.assertEqual(data["words"][0]["text"], "Hello")

    def test_partial_result(self):
        result = OCRResult(
            status="partial",
            text="Some recognized text",
            engine_name="tesseract",
            warnings=["Some words may be missing."]
        )

        self.assertEqual(result.status, "partial")
        self.assertEqual(len(result.warnings), 1)


if __name__ == "__main__":
    unittest.main()
