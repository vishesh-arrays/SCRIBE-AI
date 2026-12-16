
from pathlib import Path
from dataclasses import dataclass
from zipfile import ZipFile, BadZipFile


@dataclass
class FileDetectionResult:
    file_path: str
    extension: str
    detected_format: str | None
    is_supported: bool
    is_valid: bool
    message: str


SUPPORTED_FORMATS = {
    ".pdf": "PDF",
    ".jpg": "JPEG",
    ".jpeg": "JPEG",
    ".png": "PNG",
    ".docx": "DOCX",
    ".pptx": "PPTX",
    ".txt": "TXT",
}


def detect_file(file_path: str | Path) -> FileDetectionResult:
    """
    Identify a supported document using its content,
    then compare the detected format with its extension.
    """

    path = Path(file_path)
    extension = path.suffix.lower()

    def result(detected=None, supported=False, valid=False, message=""):
        return FileDetectionResult(
            file_path=str(path),
            extension=extension,
            detected_format=detected,
            is_supported=supported,
            is_valid=valid,
            message=message
        )

    # 1. Check whether the path exists.
    if not path.exists():
        return result(message="File does not exist.")

    if not path.is_file():
        return result(message="The provided path is not a file.")

    # 2. Check whether the extension is supported.
    if extension not in SUPPORTED_FORMATS:
        return result(message=f"Unsupported extension: {extension}")

    # 3. Read a small sample of the file.
    try:
        with path.open("rb") as file:
            header = file.read(8192)

    except PermissionError:
        return result(message="Permission denied while reading the file.")

    except OSError as error:
        return result(message=f"Could not read file: {error}")

    if not header:
        return result(message="File is empty.")

    detected_format = None

    # 4. Identify PDF.
    if header.startswith(b"%PDF-"):
        detected_format = "PDF"

    # 5. Identify PNG.
    elif header.startswith(b"\x89PNG\r\n\x1a\n"):
        detected_format = "PNG"

    # 6. Identify JPEG.
    elif header.startswith(b"\xff\xd8\xff"):
        detected_format = "JPEG"

    # 7. Identify DOCX or PPTX.
    elif header.startswith(b"PK"):
        try:
            with ZipFile(path, "r") as archive:
                names = set(archive.namelist())

                if (
                    "[Content_Types].xml" in names
                    and "word/document.xml" in names
                ):
                    detected_format = "DOCX"

                elif (
                    "[Content_Types].xml" in names
                    and "ppt/presentation.xml" in names
                ):
                    detected_format = "PPTX"

                else:
                    return result(
                        message="ZIP file detected, but it is not a recognized DOCX or PPTX."
                    )

        except BadZipFile:
            return result(message="File has a ZIP signature but is corrupted.")

        except OSError as error:
            return result(message=f"Could not inspect document: {error}")

    # 8. Identify TXT.
    else:
        try:
            if header.startswith((b"\xff\xfe", b"\xfe\xff")):
                header.decode("utf-16")
            else:
                header.decode("utf-8-sig")

            if b"\x00" in header:
                return result(message="Binary content detected; not accepted as TXT.")

            detected_format = "TXT"

        except UnicodeDecodeError:
            return result(message="File is not recognized as a supported format.")

    # 9. Compare actual format with the extension.
    expected_format = SUPPORTED_FORMATS[extension]

    if detected_format != expected_format:
        return result(
            detected=detected_format,
            supported=True,
            message=(
                f"Extension mismatch: expected {expected_format}, "
                f"but detected {detected_format}."
            )
        )

    return result(
        detected=detected_format,
        supported=True,
        valid=True,
        message=f"Successfully identified {detected_format} file."
    )
