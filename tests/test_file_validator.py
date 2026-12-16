
import unittest
import tempfile

from pathlib import Path

from pypdf import PdfWriter
from PIL import Image
from docx import Document
from pptx import Presentation

from src.ingestion.file_validator import validate_file


class TestFileValidator(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    # --------------------------------
    # HELPER FUNCTIONS
    # --------------------------------

    def create_test_pdf(self, path, encrypted=False):

        writer = PdfWriter()
        writer.add_blank_page(width=300, height=400)

        if encrypted:
            writer.encrypt("test-password")

        with open(path, "wb") as file:
            writer.write(file)

    def create_test_image(self, path, image_format="PNG"):

        image = Image.new(
            "RGB",
            (100, 100),
            color="white"
        )

        image.save(path, format=image_format)

    def create_test_docx(self, path):

        document = Document()
        document.add_paragraph("Sample test document.")
        document.save(path)

    def create_test_pptx(self, path):

        presentation = Presentation()

        presentation.slides.add_slide(
            presentation.slide_layouts[6]
        )

        presentation.save(path)

    # --------------------------------
    # PDF TESTS
    # --------------------------------

    def test_valid_pdf(self):

        path = self.folder / "sample.pdf"

        self.create_test_pdf(path)

        result = validate_file(path, "PDF")

        self.assertTrue(result["is_valid"])
        self.assertEqual(result["metadata"]["page_count"], 1)

    def test_corrupted_pdf(self):

        path = self.folder / "corrupted.pdf"

        path.write_bytes(b"%PDF-1.7\nThis is not a real PDF.")

        result = validate_file(path, "PDF")

        self.assertFalse(result["is_valid"])

    def test_encrypted_pdf(self):

        path = self.folder / "encrypted.pdf"

        self.create_test_pdf(path, encrypted=True)

        result = validate_file(path, "PDF")

        self.assertFalse(result["is_valid"])
        self.assertIn("password", result["message"].lower())

    # --------------------------------
    # IMAGE TESTS
    # --------------------------------

    def test_valid_png(self):

        path = self.folder / "sample.png"

        self.create_test_image(path, "PNG")

        result = validate_file(path, "PNG")

        self.assertTrue(result["is_valid"])
        self.assertEqual(result["metadata"]["width"], 100)

    def test_valid_jpeg(self):

        path = self.folder / "sample.jpg"

        self.create_test_image(path, "JPEG")

        result = validate_file(path, "JPEG")

        self.assertTrue(result["is_valid"])
        self.assertEqual(result["metadata"]["height"], 100)

    def test_corrupted_image(self):

        path = self.folder / "corrupted.png"

        path.write_bytes(b"This is not an image.")

        result = validate_file(path, "PNG")

        self.assertFalse(result["is_valid"])

    def test_image_format_mismatch(self):

        path = self.folder / "wrong.png"

        self.create_test_image(path, "JPEG")

        result = validate_file(path, "PNG")

        self.assertFalse(result["is_valid"])
        self.assertIn("mismatch", result["message"].lower())

    # --------------------------------
    # DOCX TESTS
    # --------------------------------

    def test_valid_docx(self):

        path = self.folder / "sample.docx"

        self.create_test_docx(path)

        result = validate_file(path, "DOCX")

        self.assertTrue(result["is_valid"])
        self.assertEqual(
            result["metadata"]["paragraph_count"], 1
        )

    def test_corrupted_docx(self):

        path = self.folder / "corrupted.docx"

        path.write_bytes(b"Not a valid DOCX document.")

        result = validate_file(path, "DOCX")

        self.assertFalse(result["is_valid"])

    # --------------------------------
    # PPTX TESTS
    # --------------------------------

    def test_valid_pptx(self):

        path = self.folder / "sample.pptx"

        self.create_test_pptx(path)

        result = validate_file(path, "PPTX")

        self.assertTrue(result["is_valid"])
        self.assertEqual(result["metadata"]["slide_count"], 1)

    def test_corrupted_pptx(self):

        path = self.folder / "corrupted.pptx"

        path.write_bytes(b"Not a valid PPTX document.")

        result = validate_file(path, "PPTX")

        self.assertFalse(result["is_valid"])

    # --------------------------------
    # TXT TESTS
    # --------------------------------

    def test_valid_txt(self):

        path = self.folder / "sample.txt"

        path.write_text(
            "Hello SCRIBE AI!\nTesting text validation.",
            encoding="utf-8"
        )

        result = validate_file(path, "TXT")

        self.assertTrue(result["is_valid"])
        self.assertEqual(result["metadata"]["line_count"], 2)

    def test_empty_txt(self):

        path = self.folder / "empty.txt"

        path.write_text("", encoding="utf-8")

        result = validate_file(path, "TXT")

        self.assertFalse(result["is_valid"])

    def test_unsupported_encoding(self):

        path = self.folder / "invalid.txt"

        path.write_bytes(b"\xff\xff\xff")

        result = validate_file(path, "TXT")

        self.assertFalse(result["is_valid"])

    # --------------------------------
    # GENERAL TESTS
    # --------------------------------

    def test_missing_file(self):

        path = self.folder / "missing.pdf"

        result = validate_file(path, "PDF")

        self.assertFalse(result["is_valid"])
        self.assertIn("does not exist", result["message"])

    def test_unsupported_format(self):

        path = self.folder / "sample.xyz"

        path.write_text("Sample content.")

        result = validate_file(path, "XYZ")

        self.assertFalse(result["is_valid"])

    def test_empty_file(self):

        path = self.folder / "empty.pdf"

        path.write_bytes(b"")

        result = validate_file(path, "PDF")

        self.assertFalse(result["is_valid"])
        self.assertIn("empty", result["message"].lower())


if __name__ == "__main__":
    unittest.main(verbosity=2)
