
from src.ingestion.ingestion_pipeline import ingest_document
from src.registry.document_registry import register_document


def ingest_and_register(file_path, database_path=None):
    """
    Ingest a document and register it in SQLite.

    Ingestion and registry failures are reported separately.
    """

    result = ingest_document(file_path)

    result["registration"] = {
        "status": "skipped",
        "reason": None
    }

    # Do not register documents that failed ingestion.
    if result.get("status") not in ("success", "partial"):
        result["registration"]["reason"] = (
            "Document ingestion was not successful."
        )
        return result

    document = result.get("document")

    if not isinstance(document, dict):
        result["registration"]["reason"] = (
            "No valid document structure was returned."
        )
        return result

    try:
        if database_path is None:
            register_document(document)
        else:
            register_document(document, database_path)

        result["registration"] = {
            "status": "registered",
            "document_id": document["document_id"],
            "reason": None
        }

    except Exception as error:
        result["registration"] = {
            "status": "failed",
            "reason": str(error)
        }

        result.setdefault("errors", []).append(
            f"Registry registration failed: {error}"
        )

    return result
