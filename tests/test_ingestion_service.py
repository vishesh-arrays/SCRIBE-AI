
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from src.ingestion.ingestion_service import ingest_and_register


class TestIngestionService(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = (
            Path(self.temp_dir.name) / "service_test.db"
        )

        self.document = {
            "document_id": "doc_101",
            "filename": "notes.pdf",
            "format": "pdf",
            "status": "success",
            "pages": []
        }

    def tearDown(self):
        self.temp_dir.cleanup()

    @patch("src.ingestion.ingestion_service.register_document")
    @patch("src.ingestion.ingestion_service.ingest_document")
    def test_successful_ingestion_and_registration(
        self, mock_ingest, mock_register
    ):
        mock_ingest.return_value = {
            "status": "success",
            "document": self.document,
            "errors": []
        }

        result = ingest_and_register(
            "notes.pdf",
            self.database_path
        )

        mock_register.assert_called_once_with(
            self.document,
            self.database_path
        )

        self.assertEqual(
            result["registration"]["status"],
            "registered"
        )

    @patch("src.ingestion.ingestion_service.register_document")
    @patch("src.ingestion.ingestion_service.ingest_document")
    def test_failed_ingestion_skips_registration(
        self, mock_ingest, mock_register
    ):
        mock_ingest.return_value = {
            "status": "failed",
            "document": None,
            "errors": ["Invalid document"]
        }

        result = ingest_and_register("bad.pdf")

        mock_register.assert_not_called()

        self.assertEqual(
            result["registration"]["status"],
            "skipped"
        )

    @patch("src.ingestion.ingestion_service.register_document")
    @patch("src.ingestion.ingestion_service.ingest_document")
    def test_partial_ingestion_can_be_registered(
        self, mock_ingest, mock_register
    ):
        mock_ingest.return_value = {
            "status": "partial",
            "document": self.document,
            "errors": []
        }

        result = ingest_and_register("notes.pdf")

        mock_register.assert_called_once()

        self.assertEqual(
            result["registration"]["status"],
            "registered"
        )

    @patch("src.ingestion.ingestion_service.register_document")
    @patch("src.ingestion.ingestion_service.ingest_document")
    def test_missing_document_skips_registration(
        self, mock_ingest, mock_register
    ):
        mock_ingest.return_value = {
            "status": "success",
            "document": None,
            "errors": []
        }

        result = ingest_and_register("notes.pdf")

        mock_register.assert_not_called()

        self.assertEqual(
            result["registration"]["status"],
            "skipped"
        )

    @patch("src.ingestion.ingestion_service.register_document")
    @patch("src.ingestion.ingestion_service.ingest_document")
    def test_registry_failure_is_reported_separately(
        self, mock_ingest, mock_register
    ):
        mock_ingest.return_value = {
            "status": "success",
            "document": self.document,
            "errors": []
        }

        mock_register.side_effect = RuntimeError(
            "Simulated database failure"
        )

        result = ingest_and_register("notes.pdf")

        self.assertEqual(result["status"], "success")

        self.assertEqual(
            result["registration"]["status"],
            "failed"
        )

        self.assertTrue(
            any(
                "Registry registration failed" in error
                for error in result["errors"]
            )
        )


if __name__ == "__main__":
    unittest.main()
