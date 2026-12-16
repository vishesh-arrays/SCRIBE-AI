
import unittest
import tempfile
from pathlib import Path

from pypdf import PdfWriter
from PIL import Image
from docx import Document

from src.ingestion.ingestion_pipeline import ingest_document


class TestIngestionPipeline(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.test_dir = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    # ---------- Test file creators ----------

    def create_pdf(self, path):
        writer = PdfWriter()
        writer.add_blank_page(width=300, height=300)

        with open(path, "wb") as file:
            writer.write(file)

    def create_png(self, path):
        image = Image.new("RGB", (100, 100), color="white")
        image.save(path, format="PNG")

    def create_jpeg(self, path):
        image = Image.new("RGB", (100, 100), color="white")
        image.save(path, format="JPEG")

    def create_docx(self, path):
        document = Document()
        document.add_paragraph("SCRIBE AI integration test.")
        document.save(path)

    def create_txt(self, path):
        path.write_text(
            "Hello SCRIBE AI!\nPipeline integration test.",
            encoding="utf-8"
        )

    # ---------- Successful ingestion ----------

    def test_valid_pdf(self):
        path = self.test_dir / "sample.pdf"
        self.create_pdf(path)

        result = ingest_document(path)

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["detection"].detected_format, "PDF")
        self.assertTrue(result["validation"]["is_valid"])
        self.assertIsNotNone(result["document"])

    def test_valid_png(self):
        path = self.test_dir / "sample.png"
        self.create_png(path)

        result = ingest_document(path)

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["detection"].detected_format, "PNG")
        self.assertTrue(result["validation"]["is_valid"])

    def test_valid_jpeg(self):
        path = self.test_dir / "sample.jpg"
        self.create_jpeg(path)

        result = ingest_document(path)

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["detection"].detected_format, "JPEG")
        self.assertTrue(result["validation"]["is_valid"])

    def test_valid_docx(self):
        path = self.test_dir / "sample.docx"
        self.create_docx(path)

        result = ingest_document(path)

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["detection"].detected_format, "DOCX")

    def test_valid_txt(self):
        path = self.test_dir / "sample.txt"
        self.create_txt(path)

        result = ingest_document(path)

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["detection"].detected_format, "TXT")

    # ---------- Detection failures ----------

    def test_missing_file(self):
        path = self.test_dir / "missing.txt"

        result = ingest_document(path)

        self.assertEqual(result["status"], "failed")
        self.assertIsNotNone(result["detection"])
        self.assertIsNone(result["validation"])
        self.assertIsNone(result["document"])
        self.assertEqual(result["errors"][0]["stage"], "detection")

    def test_unsupported_format(self):
        path = self.test_dir / "sample.xyz"
        path.write_text("Some content", encoding="utf-8")

        result = ingest_document(path)

        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["errors"][0]["stage"], "detection")

    def test_extension_format_mismatch(self):
        path = self.test_dir / "wrong.txt"
        path.write_bytes(b"%PDF-1.4")

        result = ingest_document(path)

        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["errors"][0]["stage"], "detection")

    # ---------- Validation failures ----------

    def test_corrupted_pdf(self):
        path = self.test_dir / "corrupted.pdf"
        path.write_bytes(b"%PDF-1.4 corrupted content")

        result = ingest_document(path)

        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["errors"][0]["stage"], "validation")
        self.assertIsNone(result["document"])

    
    # ---------- Loading failures ----------

    def test_loader_failure_is_reported(self):
        from unittest.mock import patch

        path = self.test_dir / "sample.txt"
        path.write_text("Valid test content.", encoding="utf-8")

        with patch(
            "src.ingestion.ingestion_pipeline.load_document",
            side_effect=RuntimeError("Simulated loader failure")
        ):
            result = ingest_document(path)

        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["errors"][0]["stage"], "loading")
        self.assertIn(
            "Simulated loader failure",
            result["errors"][0]["error"]
        )

    # ---------- Output structure ----------

    def test_result_structure(self):
        path = self.test_dir / "sample.txt"
        self.create_txt(path)

        result = ingest_document(path)

        expected_keys = {
            "status", "filename", "file_path",
            "detection", "validation", "document", "errors"
        }

        self.assertEqual(set(result.keys()), expected_keys)

    def test_document_content_is_preserved(self):
        path = self.test_dir / "sample.txt"
        self.create_txt(path)

        result = ingest_document(path)

        extracted_text = result["document"]["content_units"][0]["text"]

        self.assertIn("Hello SCRIBE AI!", extracted_text)
        self.assertIn("Pipeline integration test.", extracted_text)

    def test_original_file_is_unchanged(self):
        path = self.test_dir / "sample.txt"
        self.create_txt(path)

        original_content = path.read_bytes()
        ingest_document(path)

        self.assertEqual(path.read_bytes(), original_content)

    def test_document_id_is_generated(self):
        path = self.test_dir / "sample.txt"
        self.create_txt(path)

        result = ingest_document(path)

        self.assertTrue(result["document"]["document_id"])


if __name__ == "__main__":
    unittest.main()
