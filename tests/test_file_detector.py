
import unittest
import tempfile

from pathlib import Path
from docx import Document
from pptx import Presentation

from src.ingestion.file_detector import detect_file


class TestFileDetector(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def create_file(self, name, content):
        path = self.folder / name
        path.write_bytes(content)
        return path

    def test_pdf_detection(self):
        path = self.create_file("notes.pdf", b"%PDF-1.7\n")
        result = detect_file(path)

        self.assertEqual(result.detected_format, "PDF")
        self.assertTrue(result.is_valid)

    def test_png_detection(self):
        path = self.create_file(
            "image.png",
            b"\x89PNG\r\n\x1a\n"
        )
        result = detect_file(path)

        self.assertEqual(result.detected_format, "PNG")
        self.assertTrue(result.is_valid)

    def test_jpeg_detection(self):
        path = self.create_file(
            "image.jpg",
            b"\xff\xd8\xff"
        )
        result = detect_file(path)

        self.assertEqual(result.detected_format, "JPEG")
        self.assertTrue(result.is_valid)

    def test_txt_detection(self):
        path = self.create_file(
            "notes.txt",
            b"This is a sample text document."
        )
        result = detect_file(path)

        self.assertEqual(result.detected_format, "TXT")
        self.assertTrue(result.is_valid)

    def test_docx_detection(self):
        path = self.folder / "notes.docx"

        document = Document()
        document.add_paragraph("Sample handwritten notes transcription.")
        document.save(path)

        result = detect_file(path)

        self.assertEqual(result.detected_format, "DOCX")
        self.assertTrue(result.is_valid)

    def test_pptx_detection(self):
        path = self.folder / "presentation.pptx"

        presentation = Presentation()
        presentation.slides.add_slide(
            presentation.slide_layouts[6]
        )
        presentation.save(path)

        result = detect_file(path)

        self.assertEqual(result.detected_format, "PPTX")
        self.assertTrue(result.is_valid)

    def test_extension_mismatch(self):
        path = self.create_file(
            "wrong.pdf",
            b"\x89PNG\r\n\x1a\n"
        )
        result = detect_file(path)

        self.assertEqual(result.detected_format, "PNG")
        self.assertFalse(result.is_valid)
        self.assertTrue(result.is_supported)

    def test_missing_file(self):
        path = self.folder / "missing.pdf"
        result = detect_file(path)

        self.assertFalse(result.is_valid)
        self.assertIn("does not exist", result.message)

    def test_empty_file(self):
        path = self.create_file("empty.txt", b"")
        result = detect_file(path)

        self.assertFalse(result.is_valid)
        self.assertIn("empty", result.message)

    def test_unsupported_extension(self):
        path = self.create_file("script.exe", b"some data")
        result = detect_file(path)

        self.assertFalse(result.is_supported)
        self.assertFalse(result.is_valid)

    def test_corrupted_zip(self):
        path = self.create_file(
            "corrupted.docx",
            b"PK this is not a valid zip file"
        )
        result = detect_file(path)

        self.assertFalse(result.is_valid)
        self.assertIn("corrupted", result.message)


if __name__ == "__main__":
    unittest.main(verbosity=2)
