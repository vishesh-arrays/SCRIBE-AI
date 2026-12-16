
from pathlib import Path
from uuid import uuid4

from pypdf import PdfReader
from PIL import Image
from docx import Document
from pptx import Presentation


def create_document_structure(path, detected_format):
    """
    Create a common document structure.

    User-editable metadata is kept separate from
    system-generated metadata.
    """

    return {
        "document_id": str(uuid4()),
        "filename": path.name,
        "format": detected_format,
        "status": "processing",

        "user_metadata": {
            "display_title": path.stem,
            "subject": "",
            "description": "",
            "tags": [],
            "preferred_language": ""
        },

        "content_units": [],
        "errors": [],

        "system_metadata": {
            "file_size_bytes": path.stat().st_size
        }
    }


def add_content_unit(
    document,
    unit_type,
    unit_index,
    text="",
    extraction_status="success",
    **extra
):
    """
    Add extracted content while preserving its source location.
    """

    unit = {
        "unit_id": str(uuid4()),
        "unit_type": unit_type,
        "unit_index": unit_index,
        "text": text,
        "extraction_status": extraction_status
    }

    unit.update(extra)
    document["content_units"].append(unit)


def load_pdf(path, document):
    """Extract text from each PDF page independently."""

    reader = PdfReader(str(path), strict=True)

    if reader.is_encrypted:
        raise ValueError("Password-protected PDF cannot be loaded.")

    document["system_metadata"]["page_count"] = len(reader.pages)

    for page_number, page in enumerate(reader.pages, start=1):

        try:
            text = page.extract_text() or ""

            if text.strip():
                status = "success"
            else:
                status = "ocr_required"

            add_content_unit(
                document,
                unit_type="page",
                unit_index=page_number,
                text=text,
                extraction_status=status
            )

        except Exception as error:

            document["errors"].append({
                "source": f"page {page_number}",
                "error": str(error)
            })

            add_content_unit(
                document,
                unit_type="page",
                unit_index=page_number,
                extraction_status="failed"
            )


def load_image(path, document):
    """
    Record image information.

    Actual text recognition will be handled by
    the future OCR/handwriting pipeline.
    """

    with Image.open(path) as image:

        document["system_metadata"]["image"] = {
            "width": image.width,
            "height": image.height,
            "mode": image.mode,
            "format": image.format
        }

    add_content_unit(
        document,
        unit_type="image",
        unit_index=1,
        text="",
        extraction_status="ocr_pending"
    )


def load_docx(path, document):
    """Extract paragraphs and tables from DOCX."""

    doc = Document(str(path))

    document["system_metadata"]["paragraph_count"] = len(
        doc.paragraphs
    )

    document["system_metadata"]["table_count"] = len(
        doc.tables
    )

    for index, paragraph in enumerate(doc.paragraphs, start=1):

        if paragraph.text.strip():

            add_content_unit(
                document,
                unit_type="paragraph",
                unit_index=index,
                text=paragraph.text,
                style=paragraph.style.name
            )

    for table_index, table in enumerate(doc.tables, start=1):

        rows = []

        for row in table.rows:
            rows.append([
                cell.text for cell in row.cells
            ])

        add_content_unit(
            document,
            unit_type="table",
            unit_index=table_index,
            text="",
            rows=rows
        )


def load_pptx(path, document):
    """Extract text from each PowerPoint slide."""

    presentation = Presentation(str(path))

    document["system_metadata"]["slide_count"] = len(
        presentation.slides
    )

    for slide_number, slide in enumerate(
        presentation.slides,
        start=1
    ):

        slide_text = []

        for shape in slide.shapes:

            if shape.has_text_frame:

                if shape.text.strip():
                    slide_text.append(shape.text)

            if shape.has_table:

                table_rows = []

                for row in shape.table.rows:
                    table_rows.append([
                        cell.text for cell in row.cells
                    ])

                add_content_unit(
                    document,
                    unit_type="table",
                    unit_index=slide_number,
                    text="",
                    slide_number=slide_number,
                    rows=table_rows
                )

        text = "\n".join(slide_text)

        add_content_unit(
            document,
            unit_type="slide",
            unit_index=slide_number,
            text=text,
            extraction_status=(
                "success" if text.strip() else "empty"
            )
        )



def load_txt(path, document):
    raw_data = path.read_bytes()

    if raw_data.startswith((b"\xff\xfe", b"\xfe\xff")):
        text = raw_data.decode("utf-16")
    else:
        text = raw_data.decode("utf-8-sig")

    # Normalize Windows and old Mac line endings to \n.
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    add_content_unit(
        document,
        "text",
        1,
        text,
        "success" if text.strip() else "empty"
    )

    document["system_metadata"]["character_count"] = len(text)
    document["system_metadata"]["line_count"] = len(text.splitlines())



def load_document(file_path, detected_format):
    """
    Main document loading function.

    Input:
        file_path
        detected_format

    Output:
        Common structured document dictionary.
    """

    path = Path(file_path)

    if not path.exists():
        return {
            "status": "failed",
            "errors": [{"error": "File does not exist."}]
        }

    if not path.is_file():
        return {
            "status": "failed",
            "errors": [{"error": "Path is not a file."}]
        }

    try:
        document = create_document_structure(
            path,
            detected_format
        )
    except OSError as error:
        return {
            "status": "failed",
            "errors": [{"error": str(error)}]
        }

    loaders = {
        "PDF": load_pdf,
        "PNG": load_image,
        "JPEG": load_image,
        "DOCX": load_docx,
        "PPTX": load_pptx,
        "TXT": load_txt
    }

    loader = loaders.get(detected_format)

    if loader is None:
        document["status"] = "failed"
        document["errors"].append({
            "error": "Unsupported document format."
        })
        return document

    try:
        loader(path, document)

    except Exception as error:
        document["errors"].append({
            "source": "document",
            "error": f"{type(error).__name__}: {error}"
        })

    if document["errors"] and document["content_units"]:
        document["status"] = "partial"

    elif document["errors"]:
        document["status"] = "failed"

    else:
        document["status"] = "loaded"

    return document
