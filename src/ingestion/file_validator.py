
from pathlib import Path

from pypdf import PdfReader
from PIL import Image, UnidentifiedImageError
from docx import Document
from pptx import Presentation


SUPPORTED_FORMATS = {
    "PDF",
    "PNG",
    "JPEG",
    "DOCX",
    "PPTX",
    "TXT"
}


def validate_file(file_path: str | Path, detected_format: str) -> dict:
    """
    Validate a document by opening it with its appropriate library.

    Responsibilities:
    - Check file existence and size.
    - Validate actual document structure.
    - Extract basic metadata.
    - Return structured errors instead of crashing.
    - Never modify the original file.

    This module does not use PyMuPDF.
    """

    path = Path(file_path)

    result = {
        "file_path": str(path),
        "format": detected_format,
        "is_valid": False,
        "message": "",
        "metadata": {}
    }

    # 1. Check format argument.
    if detected_format not in SUPPORTED_FORMATS:
        result["message"] = "Unsupported document format."
        return result

    # 2. Check file existence.
    if not path.exists():
        result["message"] = "File does not exist."
        return result

    if not path.is_file():
        result["message"] = "Path is not a file."
        return result

    # 3. Check file size.
    try:
        file_size = path.stat().st_size
    except OSError as error:
        result["message"] = f"Could not access file: {error}"
        return result

    if file_size == 0:
        result["message"] = "File is empty."
        return result

    result["metadata"]["file_size_bytes"] = file_size

    try:

        # --------------------------------
        # PDF VALIDATION
        # --------------------------------
        if detected_format == "PDF":

            reader = PdfReader(str(path), strict=True)

            if reader.is_encrypted:
                result["message"] = "PDF is password protected."
                return result

            page_count = len(reader.pages)

            if page_count == 0:
                result["message"] = "PDF contains no pages."
                return result

            result["metadata"]["page_count"] = page_count

            result["metadata"]["metadata"] = (
                dict(reader.metadata)
                if reader.metadata
                else {}
            )

        # --------------------------------
        # IMAGE VALIDATION
        # --------------------------------
        elif detected_format in ("PNG", "JPEG"):

            # First pass: verify image integrity.
            with Image.open(path) as image:
                image.verify()

            # Second pass: reopen to read metadata.
            with Image.open(path) as image:

                actual_format = image.format

                expected_format = (
                    "PNG" if detected_format == "PNG"
                    else "JPEG"
                )

                if actual_format != expected_format:
                    result["message"] = (
                        f"Image format mismatch: expected "
                        f"{expected_format}, found {actual_format}."
                    )
                    return result

                result["metadata"]["width"] = image.width
                result["metadata"]["height"] = image.height
                result["metadata"]["mode"] = image.mode
                result["metadata"]["image_format"] = actual_format

        # --------------------------------
        # DOCX VALIDATION
        # --------------------------------
        elif detected_format == "DOCX":

            document = Document(str(path))

            result["metadata"]["paragraph_count"] = len(
                document.paragraphs
            )

            result["metadata"]["table_count"] = len(
                document.tables
            )

        # --------------------------------
        # PPTX VALIDATION
        # --------------------------------
        elif detected_format == "PPTX":

            presentation = Presentation(str(path))

            slide_count = len(presentation.slides)

            if slide_count == 0:
                result["message"] = (
                    "Presentation contains no slides."
                )
                return result

            result["metadata"]["slide_count"] = slide_count

        # --------------------------------
        # TXT VALIDATION
        # --------------------------------
        elif detected_format == "TXT":

            raw_data = path.read_bytes()

            # Detect supported text encodings.
            if raw_data.startswith((b"\xff\xfe", b"\xfe\xff")):
                text = raw_data.decode("utf-16")

            else:
                text = raw_data.decode("utf-8-sig")

            if "\x00" in text:
                result["message"] = (
                    "Unexpected binary content in TXT file."
                )
                return result

            if not text.strip():
                result["message"] = (
                    "TXT contains no readable text."
                )
                return result

            result["metadata"]["character_count"] = len(text)
            result["metadata"]["line_count"] = len(
                text.splitlines()
            )

        # --------------------------------
        # SUCCESS
        # --------------------------------

        result["is_valid"] = True
        result["message"] = "File validation successful."

    except UnidentifiedImageError:
        result["message"] = "Image format is invalid or corrupted."

    except Image.DecompressionBombError:
        result["message"] = "Image exceeds the permitted decompression size."

    except UnicodeDecodeError:
        result["message"] = "TXT encoding is not supported."

    except Exception as error:
        result["message"] = (
            f"Validation failed: {type(error).__name__}: {error}"
        )

    return result
