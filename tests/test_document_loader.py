
import unittest
import tempfile

from pathlib import Path

from pypdf import PdfWriter
from PIL import Image
from docx import Document
from pptx import Presentation
from pptx.util import Inches

from src.ingestion.document_loader import load_document


class TestDocumentLoader(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    # --------------------------------
    # HELPER FUNCTIONS
    # --------------------------------

    def create_pdf(self, path, pages=1):

        writer = PdfWriter()

        for _ in range(pages):
            writer.add_blank_page(width=300, height=400)

        with open(path, "wb") as file:
            writer.write(file)

    def create_image(self, path, image_format="PNG"):

        image = Image.new("RGB", (100, 80), "white")
        image.save(path, format=image_format)

    def create_docx(self, path):

        document = Document()

        document.add_paragraph(
            "First paragraph of the document."
        )

        document.add_paragraph(
            "Second paragraph of the document."
        )

        table = document.add_table(rows=1, cols=2)

        table.cell(0, 0).text = "Name"
        table.cell(0, 1).text = "Value"

        document.save(path)

    def create_pptx(self, path):

        presentation = Presentation()

        slide1 = presentation.slides.add_slide(
            presentation.slide_layouts[6]
        )

        textbox = slide1.shapes.add_textbox(
            Inches(1), Inches(1),
            Inches(5), Inches(1)
        )

        textbox.text = "First slide content."

        slide2 = presentation.slides.add_slide(
            presentation.slide_layouts[6]
        )

        textbox2 = slide2.shapes.add_textbox(
            Inches(1), Inches(1),
            Inches(5), Inches(1)
        )

        textbox2.text = "Second slide content."

        presentation.save(path)

    # --------------------------------
    # PDF TESTS
    # --------------------------------

    def test_pdf_loading(self):

        path = self.folder / "sample.pdf"
        self.create_pdf(path, pages=3)

        result = load_document(path, "PDF")

        self.assertEqual(result["status"], "loaded")
        self.assertEqual(len(result["content_units"]), 3)
        self.assertEqual(
            result["content_units"][0]["unit_index"], 1
        )

    def test_empty_pdf_pages_require_ocr(self):

        path = self.folder / "scanned.pdf"
        self.create_pdf(path)

        result = load_document(path, "PDF")

        self.assertEqual(
            result["content_units"][0]["extraction_status"],
            "ocr_required"
        )

    def test_corrupted_pdf(self):

        path = self.folder / "broken.pdf"
        path.write_bytes(b"Not a valid PDF")

        result = load_document(path, "PDF")

        self.assertEqual(result["status"], "failed")

    # --------------------------------
    # IMAGE TESTS
    # --------------------------------

    def test_png_loading(self):

        path = self.folder / "sample.png"
        self.create_image(path)

        result = load_document(path, "PNG")

        self.assertEqual(result["status"], "loaded")
        self.assertEqual(
            result["content_units"][0]["extraction_status"],
            "ocr_pending"
        )

        self.assertEqual(
            result["system_metadata"]["image"]["width"], 100
        )

    def test_jpeg_loading(self):

        path = self.folder / "sample.jpg"
        self.create_image(path, "JPEG")

        result = load_document(path, "JPEG")

        self.assertEqual(result["status"], "loaded")

    def test_corrupted_image(self):

        path = self.folder / "broken.png"
        path.write_bytes(b"Not an image")

        result = load_document(path, "PNG")

        self.assertEqual(result["status"], "failed")

    # --------------------------------
    # DOCX TESTS
    # --------------------------------

    def test_docx_loading(self):

        path = self.folder / "sample.docx"
        self.create_docx(path)

        result = load_document(path, "DOCX")

        self.assertEqual(result["status"], "loaded")

        self.assertEqual(
            result["system_metadata"]["paragraph_count"], 2
        )

        self.assertEqual(
            result["system_metadata"]["table_count"], 1
        )

    def test_docx_content_extraction(self):

        path = self.folder / "sample.docx"
        self.create_docx(path)

        result = load_document(path, "DOCX")

        extracted_text = [
            unit["text"]
            for unit in result["content_units"]
        ]

        self.assertIn(
            "First paragraph of the document.",
            extracted_text
        )

    def test_corrupted_docx(self):

        path = self.folder / "broken.docx"
        path.write_bytes(b"Invalid DOCX")

        result = load_document(path, "DOCX")

        self.assertEqual(result["status"], "failed")

    # --------------------------------
    # PPTX TESTS
    # --------------------------------

    def test_pptx_loading(self):

        path = self.folder / "sample.pptx"
        self.create_pptx(path)

        result = load_document(path, "PPTX")

        self.assertEqual(result["status"], "loaded")
        self.assertEqual(
            result["system_metadata"]["slide_count"], 2
        )

    def test_pptx_content_extraction(self):

        path = self.folder / "sample.pptx"
        self.create_pptx(path)

        result = load_document(path, "PPTX")

        extracted_text = [
            unit["text"]
            for unit in result["content_units"]
            if unit["unit_type"] == "slide"
        ]

        self.assertIn("First slide content.", extracted_text)
        self.assertIn("Second slide content.", extracted_text)

    def test_corrupted_pptx(self):

        path = self.folder / "broken.pptx"
        path.write_bytes(b"Invalid PPTX")

        result = load_document(path, "PPTX")

        self.assertEqual(result["status"], "failed")

    # --------------------------------
    # TXT TESTS
    # --------------------------------

    def test_txt_loading(self):

        path = self.folder / "sample.txt"

        path.write_text(
            "First line.\nSecond line.",
            encoding="utf-8"
        )

        result = load_document(path, "TXT")

        self.assertEqual(result["status"], "loaded")

        self.assertEqual(
            result["system_metadata"]["line_count"], 2
        )

    def test_txt_content_preservation(self):

        path = self.folder / "sample.txt"

        original_text = "Hello SCRIBE AI!\nTesting extraction."

        path.write_text(original_text, encoding="utf-8")

        result = load_document(path, "TXT")

        self.assertEqual(
            result["content_units"][0]["text"],
            original_text
        )

    def test_corrupted_txt_encoding(self):

        path = self.folder / "broken.txt"
        path.write_bytes(b"\xff\xff\xff")

        result = load_document(path, "TXT")

        self.assertEqual(result["status"], "failed")

    # --------------------------------
    # GENERAL TESTS
    # --------------------------------

    def test_missing_file(self):

        path = self.folder / "missing.pdf"

        result = load_document(path, "PDF")

        self.assertEqual(result["status"], "failed")

    def test_unsupported_format(self):

        path = self.folder / "sample.xyz"
        path.write_text("Some content.")

        result = load_document(path, "XYZ")

        self.assertEqual(result["status"], "failed")

    def test_user_metadata(self):

        path = self.folder / "notes.txt"
        path.write_text("Sample notes.")

        result = load_document(path, "TXT")

        self.assertEqual(
            result["user_metadata"]["display_title"],
            "notes"
        )

        self.assertEqual(
            result["user_metadata"]["subject"], ""
        )

    def test_unique_document_ids(self):

        path = self.folder / "notes.txt"
        path.write_text("Sample notes.")

        first = load_document(path, "TXT")
        second = load_document(path, "TXT")

        self.assertNotEqual(
            first["document_id"],
            second["document_id"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
