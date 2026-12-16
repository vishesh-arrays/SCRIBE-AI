
from pathlib import Path

from src.ingestion.file_detector import detect_file
from src.ingestion.file_validator import validate_file
from src.ingestion.document_loader import load_document


def ingest_document(file_path: str | Path) -> dict:
    """
    Complete document ingestion pipeline.

    Flow:
    1. Detect file format.
    2. Validate document structure.
    3. Load and extract document content.
    4. Return structured results.

    Original files are never modified.
    """

    path = Path(file_path)

    result = {
        "status": "failed",
        "filename": path.name,
        "file_path": str(path),
        "detection": None,
        "validation": None,
        "document": None,
        "errors": []
    }

    # Step 1: Detect file
    detection = detect_file(path)

    result["detection"] = detection

    if not detection.is_supported or not detection.is_valid:
        result["errors"].append({
            "stage": "detection",
            "error": detection.message
        })
        return result

    detected_format = detection.detected_format

    # Step 2: Validate file
    validation = validate_file(path, detected_format)

    result["validation"] = validation

    if not validation["is_valid"]:
        result["errors"].append({
            "stage": "validation",
            "error": validation["message"]
        })
        return result

    # Step 3: Load document
    try:
        document = load_document(path, detected_format)

    except Exception as error:
        result["errors"].append({
            "stage": "loading",
            "error": str(error)
        })
        return result

    result["document"] = document

    # Step 4: Handle loading status
    if document["status"] == "failed":
        result["errors"].extend([
            {
                "stage": "loading",
                "error": error
            }
            for error in document["errors"]
        ])
        return result

    if document["status"] == "partial":
        result["status"] = "partial"
        result["errors"].extend([
            {
                "stage": "loading",
                "error": error
            }
            for error in document["errors"]
        ])
        return result

    result["status"] = "success"

    return result
