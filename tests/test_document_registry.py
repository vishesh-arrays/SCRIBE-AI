
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from src.registry.document_registry import (
    initialize_registry,
    register_document,
    get_document,
    list_documents,
)


class TestDocumentRegistry(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = (
            Path(self.temp_dir.name) / "test_registry.db"
        )

        self.document = {
            "document_id": "doc_001",
            "filename": "notes.pdf",
            "format": "pdf",
            "status": "success",
            "pages": [
                {
                    "page_number": 1,
                    "content": "Sample document text."
                }
            ]
        }

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_initialize_creates_database(self):
        initialize_registry(self.database_path)

        self.assertTrue(self.database_path.exists())

    def test_register_and_retrieve_document(self):
        register_document(
            self.document,
            self.database_path
        )

        result = get_document(
            "doc_001",
            self.database_path
        )

        self.assertEqual(result, self.document)

    def test_missing_document_returns_none(self):
        result = get_document(
            "unknown_id",
            self.database_path
        )

        self.assertIsNone(result)

    def test_list_documents(self):
        register_document(
            self.document,
            self.database_path
        )

        documents = list_documents(self.database_path)

        self.assertEqual(len(documents), 1)
        self.assertEqual(
            documents[0]["document_id"],
            "doc_001"
        )
        self.assertEqual(
            documents[0]["filename"],
            "notes.pdf"
        )

    def test_duplicate_document_id_is_rejected(self):
        register_document(
            self.document,
            self.database_path
        )

        with self.assertRaises(sqlite3.IntegrityError):
            register_document(
                self.document,
                self.database_path
            )

    def test_invalid_document_type_is_rejected(self):
        with self.assertRaises(TypeError):
            register_document(
                "not a dictionary",
                self.database_path
            )

    def test_missing_required_field_is_rejected(self):
        invalid_document = {
            "document_id": "doc_002",
            "filename": "notes.pdf",
            "format": "pdf"
        }

        with self.assertRaises(ValueError):
            register_document(
                invalid_document,
                self.database_path
            )

    def test_unicode_content_is_preserved(self):
        unicode_document = {
            **self.document,
            "document_id": "doc_003",
            "pages": [
                {
                    "page_number": 1,
                    "content": "नमस्ते! Café. 中文."
                }
            ]
        }

        register_document(
            unicode_document,
            self.database_path
        )

        result = get_document(
            "doc_003",
            self.database_path
        )

        self.assertEqual(result, unicode_document)


if __name__ == "__main__":
    unittest.main()
