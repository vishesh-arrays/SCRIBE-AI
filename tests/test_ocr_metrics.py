
import unittest

from src.evaluation.ocr_metrics import (
    character_error_rate,
    word_error_rate,
    evaluate_ocr,
    evaluate_ocr_corpus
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

class TestEvaluateOCRCorpus(unittest.TestCase):
    def test_whitespace_only_reference(self):
        with self.assertRaises(ValueError):
            evaluate_ocr_corpus(["   "], ["HELLO"])
            
    def test_perfect_corpus(self):
        references = ["HELLO WORLD", "SCRIBE AI"]
        hypotheses = ["HELLO WORLD", "SCRIBE AI"]

        result = evaluate_ocr_corpus(references, hypotheses)

        self.assertEqual(result["cer"], 0.0)
        self.assertEqual(result["wer"], 0.0)

    def test_corpus_character_error_rate(self):
        references = ["HELLO", "WORLD"]
        hypotheses = ["HELXO", "WORXD"]

        result = evaluate_ocr_corpus(references, hypotheses)

        self.assertAlmostEqual(result["cer"], 0.2)

    def test_corpus_word_error_rate(self):
        references = ["HELLO WORLD", "SCRIBE AI"]
        hypotheses = ["HELXO WORLD", "SCRIBE Al"]

        result = evaluate_ocr_corpus(references, hypotheses)

        self.assertAlmostEqual(result["wer"], 0.5)

    def test_empty_hypothesis(self):
        references = ["HELLO"]
        hypotheses = [""]

        result = evaluate_ocr_corpus(references, hypotheses)

        self.assertEqual(result["cer"], 1.0)
        self.assertEqual(result["wer"], 1.0)

    def test_mismatched_list_lengths(self):
        with self.assertRaises(ValueError):
            evaluate_ocr_corpus(
                ["HELLO", "WORLD"],
                ["HELLO"]
            )

    def test_empty_reference_list(self):
        with self.assertRaises(ValueError):
            evaluate_ocr_corpus([], [])

    def test_invalid_input_type(self):
        with self.assertRaises(TypeError):
            evaluate_ocr_corpus("HELLO", ["HELLO"])

    def test_empty_reference_text(self):
        with self.assertRaises(ValueError):
            evaluate_ocr_corpus([""], ["HELLO"])
