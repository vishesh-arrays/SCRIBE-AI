
def _validate_inputs(reference: str, hypothesis: str):
    if not isinstance(reference, str):
        raise TypeError("Reference must be a string.")

    if not isinstance(hypothesis, str):
        raise TypeError("Hypothesis must be a string.")

    if not reference:
        raise ValueError("Reference text cannot be empty.")


def _edit_distance(reference: list, hypothesis: list) -> int:
    """
    Calculate Levenshtein edit distance.

    Operations:
    - Substitution
    - Deletion
    - Insertion
    """

    previous_row = list(range(len(hypothesis) + 1))

    for i, ref_item in enumerate(reference, start=1):
        current_row = [i]

        for j, hyp_item in enumerate(hypothesis, start=1):
            substitution_cost = (
                0 if ref_item == hyp_item else 1
            )

            current_row.append(
                min(
                    current_row[j - 1] + 1,
                    previous_row[j] + 1,
                    previous_row[j - 1] + substitution_cost
                )
            )

        previous_row = current_row

    return previous_row[-1]


def character_error_rate(reference: str, hypothesis: str) -> float:
    """
    Calculate Character Error Rate.

    Spaces and punctuation are included.
    Returns a value such as 0.05 for 5%.
    """

    _validate_inputs(reference, hypothesis)

    distance = _edit_distance(
        list(reference),
        list(hypothesis)
    )

    return distance / len(reference)


def word_error_rate(reference: str, hypothesis: str) -> float:
    """
    Calculate Word Error Rate.

    Words are separated using whitespace.
    Returns a value such as 0.10 for 10%.
    """

    _validate_inputs(reference, hypothesis)

    reference_words = reference.split()
    hypothesis_words = hypothesis.split()

    distance = _edit_distance(
        reference_words,
        hypothesis_words
    )

    return distance / len(reference_words)


def evaluate_ocr(reference: str, hypothesis: str) -> dict:
    """
    Calculate both CER and WER for an OCR result.
    """

    _validate_inputs(reference, hypothesis)

    return {
        "cer": character_error_rate(reference, hypothesis),
        "wer": word_error_rate(reference, hypothesis)
    }

def evaluate_ocr_corpus(
    references: list[str],
    hypotheses: list[str]
) -> dict:
    """
    Calculate corpus-level CER and WER across multiple OCR samples.

    Each reference is compared with its corresponding hypothesis.
    """
    if not isinstance(references, list):
        raise TypeError("references must be a list.")

    if not isinstance(hypotheses, list):
        raise TypeError("hypotheses must be a list.")

    if len(references) != len(hypotheses):
        raise ValueError(
            "References and hypotheses must have equal lengths."
        )

    if not references:
        raise ValueError("At least one sample is required.")

    total_character_errors = 0
    total_reference_characters = 0

    total_word_errors = 0
    total_reference_words = 0

    for reference, hypothesis in zip(references, hypotheses):
        _validate_inputs(reference, hypothesis)
        if not reference.split():
            raise ValueError(
                "Reference text must contain at least one word."
            )
        reference_characters = list(reference)
        hypothesis_characters = list(hypothesis)

        reference_words = reference.split()
        hypothesis_words = hypothesis.split()

        total_character_errors += _edit_distance(
            reference_characters,
            hypothesis_characters
        )

        total_reference_characters += len(reference_characters)

        total_word_errors += _edit_distance(
            reference_words,
            hypothesis_words
        )

        total_reference_words += len(reference_words)

    return {
        "cer": total_character_errors / total_reference_characters,
        "wer": total_word_errors / total_reference_words
    }
