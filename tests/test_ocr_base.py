
import unittest
from pathlib import Path

from src.ocr.base import BaseOCREngine
from src.ocr.ocr_result import OCRResult


class DummyOCREngine(BaseOCREngine):

    @property
    def engine_name(self):
        return "dummy"

    @property
    def engine_version(self):
        return "1.0"

    def is_available(self):
        return True

    def recognize(self, image_path):
        return OCRResult(
            status="success",
            text="Test recognition",
            engine_name=self.engine_name,
            engine_version=self.engine_version
        )


class TestBaseOCREngine(unittest.TestCase):

    def test_abstract_class_cannot_be_instantiated(self):
        with self.assertRaises(TypeError):
            BaseOCREngine()

    def test_engine_metadata(self):
        engine = DummyOCREngine()

        self.assertEqual(engine.engine_name, "dummy")
        self.assertEqual(engine.engine_version, "1.0")

    def test_engine_availability(self):
        engine = DummyOCREngine()

        self.assertTrue(engine.is_available())

    def test_recognition_returns_ocr_result(self):
        engine = DummyOCREngine()

        result = engine.recognize(Path("sample.png"))

        self.assertIsInstance(result, OCRResult)
        self.assertEqual(result.text, "Test recognition")


if __name__ == "__main__":
    unittest.main()
