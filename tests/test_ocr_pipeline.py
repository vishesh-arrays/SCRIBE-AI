
import unittest
from pathlib import Path
from unittest.mock import Mock

from src.ocr.base import BaseOCREngine
from src.ocr.ocr_pipeline import OCRPipeline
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
            text="Recognized text",
            engine_name=self.engine_name,
            engine_version=self.engine_version
        )


class TestOCRPipeline(unittest.TestCase):

    def setUp(self):
        self.engine = DummyOCREngine()
        self.pipeline = OCRPipeline(self.engine)

    def test_successful_processing(self):
        result = self.pipeline.process("sample.png")

        self.assertEqual(result.status, "success")
        self.assertEqual(result.text, "Recognized text")

    def test_engine_unavailable(self):
        self.engine.is_available = Mock(return_value=False)

        result = self.pipeline.process("sample.png")

        self.assertEqual(result.status, "failed")
        self.assertIn(
            "OCR engine is not available.",
            result.errors
        )

    def test_engine_exception(self):
        self.engine.recognize = Mock(
            side_effect=RuntimeError("Recognition crashed")
        )

        result = self.pipeline.process("sample.png")

        self.assertEqual(result.status, "failed")
        self.assertIn(
            "Recognition crashed",
            result.errors[0]
        )

    def test_invalid_engine_result(self):
        self.engine.recognize = Mock(return_value="invalid")

        result = self.pipeline.process("sample.png")

        self.assertEqual(result.status, "failed")
        self.assertIn(
            "OCR engine returned an invalid result.",
            result.errors
        )

    def test_partial_result_is_preserved(self):
        self.engine.recognize = Mock(
            return_value=OCRResult(
                status="partial",
                text="Partially recognized",
                engine_name="dummy",
                warnings=["Some text may be missing."]
            )
        )

        result = self.pipeline.process("sample.png")

        self.assertEqual(result.status, "partial")
        self.assertEqual(
            result.warnings,
            ["Some text may be missing."]
        )

    def test_failed_engine_result_is_preserved(self):
        self.engine.recognize = Mock(
            return_value=OCRResult(
                status="failed",
                text="",
                engine_name="dummy",
                errors=["Recognition failed."]
            )
        )

        result = self.pipeline.process("sample.png")

        self.assertEqual(result.status, "failed")
        self.assertIn("Recognition failed.", result.errors)

    def test_path_object_is_supported(self):
        image_path = Path("sample.png")

        result = self.pipeline.process(image_path)

        self.assertEqual(result.status, "success")

    def test_pipeline_uses_configured_engine(self):
        self.engine.recognize = Mock(
            return_value=OCRResult(
                status="success",
                text="Custom result",
                engine_name="dummy"
            )
        )

        result = self.pipeline.process("sample.png")

        self.engine.recognize.assert_called_once_with("sample.png")
        self.assertEqual(result.text, "Custom result")


if __name__ == "__main__":
    unittest.main()
