
import sqlite3
import json

from pathlib import Path
from datetime import datetime, timezone


# Default database location
DEFAULT_DATABASE_PATH = (
    Path(__file__).resolve().parents[2]
    / "database"
    / "scribe_registry.db"
)


def get_connection(database_path=DEFAULT_DATABASE_PATH):
    """
    Create a SQLite database connection.
    Automatically creates the database directory.
    """

    path = Path(database_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(str(path))
    connection.row_factory = sqlite3.Row

    return connection


def initialize_registry(database_path=DEFAULT_DATABASE_PATH):
    """
    Create the document registry table if it doesn't exist.
    """

    connection = get_connection(database_path)

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                document_id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                file_path TEXT NOT NULL,
                format TEXT NOT NULL,
                status TEXT NOT NULL,
                document_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        connection.commit()

    finally:
        connection.close()


def register_document(document, database_path=DEFAULT_DATABASE_PATH):
    """
    Store a complete loaded document in the registry.

    The original document file is never modified.
    """

    required_fields = [
        "document_id",
        "filename",
        "format",
        "status"
    ]

    if not isinstance(document, dict):
        raise TypeError("Document must be a dictionary.")

    for field in required_fields:
        if not document.get(field):
            raise ValueError(f"Missing required field: {field}")

    initialize_registry(database_path)

    document_json = json.dumps(
        document,
        ensure_ascii=False
    )

    created_at = datetime.now(timezone.utc).isoformat()

    connection = get_connection(database_path)

    try:
        connection.execute("""
            INSERT INTO documents (
                document_id,
                filename,
                file_path,
                format,
                status,
                document_json,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            document["document_id"],
            document["filename"],
            document.get("file_path", ""),
            document["format"],
            document["status"],
            document_json,
            created_at
        ))

        connection.commit()

    finally:
        connection.close()

    return True


def get_document(document_id, database_path=DEFAULT_DATABASE_PATH):
    """
    Retrieve a complete document using its unique ID.
    Returns None if the document does not exist.
    """

    initialize_registry(database_path)

    connection = get_connection(database_path)

    try:
        row = connection.execute("""
            SELECT document_json
            FROM documents
            WHERE document_id = ?
        """, (document_id,)).fetchone()

        if row is None:
            return None

        return json.loads(row["document_json"])

    finally:
        connection.close()


def list_documents(database_path=DEFAULT_DATABASE_PATH):
    """
    Return a summary of all registered documents.
    """

    initialize_registry(database_path)

    connection = get_connection(database_path)

    try:
        rows = connection.execute("""
            SELECT
                document_id,
                filename,
                format,
                status,
                created_at
            FROM documents
            ORDER BY created_at DESC
        """).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()
