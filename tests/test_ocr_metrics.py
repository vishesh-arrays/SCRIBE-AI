
import unittest

from src.evaluation.ocr_metrics import (
    character_error_rate,
    word_error_rate,
    evaluate_ocr
)


class TestOCRMetrics(unittest.TestCase):

    def test_identical_text_cer(self):
        self.assertEqual(
            character_error_rate("Hello world", "Hello world"),
            0.0
        )

    def test_identical_text_wer(self):
        self.assertEqual(
            word_error_rate("Hello world", "Hello world"),
            0.0
        )

    def test_character_substitution(self):
        result = character_error_rate("cat", "bat")

        self.assertAlmostEqual(result, 1 / 3)

    def test_character_deletion(self):
        result = character_error_rate("cat", "ct")

        self.assertAlmostEqual(result, 1 / 3)

    def test_character_insertion(self):
        result = character_error_rate("cat", "cart")

        self.assertAlmostEqual(result, 1 / 3)

    def test_word_substitution(self):
        result = word_error_rate(
            "the cat sleeps",
            "the dog sleeps"
        )

        self.assertAlmostEqual(result, 1 / 3)

    def test_word_deletion(self):
        result = word_error_rate(
            "the cat sleeps",
            "the sleeps"
        )

        self.assertAlmostEqual(result, 1 / 3)

    def test_word_insertion(self):
        result = word_error_rate(
            "the cat sleeps",
            "the small cat sleeps"
        )

        self.assertAlmostEqual(result, 1 / 3)

    def test_empty_hypothesis(self):
        self.assertEqual(
            character_error_rate("hello", ""),
            1.0
        )

        self.assertEqual(
            word_error_rate("hello world", ""),
            1.0
        )

    def test_empty_reference_is_rejected(self):
        with self.assertRaises(ValueError):
            character_error_rate("", "hello")

        with self.assertRaises(ValueError):
            word_error_rate("", "hello")

    def test_invalid_input_type(self):
        with self.assertRaises(TypeError):
            character_error_rate(123, "hello")

        with self.assertRaises(TypeError):
            word_error_rate("hello", None)

    def test_combined_evaluation(self):
        result = evaluate_ocr(
            "Hello world",
            "Hello word"
        )

        self.assertIn("cer", result)
        self.assertIn("wer", result)
        self.assertGreater(result["cer"], 0)
        self.assertGreater(result["wer"], 0)


if __name__ == "__main__":
    unittest.main()
