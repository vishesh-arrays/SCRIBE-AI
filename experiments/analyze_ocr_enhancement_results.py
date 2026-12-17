
"""
Analyze SCRIBE AI OCR enhancement experiment results.

Inputs:
    - OCR enhancement results CSV
    - OCR benchmark v2 manifest

Outputs:
    - analysis_report.txt
    - analysis_summary.csv
    - failure_analysis.csv
    - cer_comparison.png
    - wer_comparison.png
    - category_heatmap.png
    - enhancement_impact.png
"""

import csv
import json
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt


PROJECT_ROOT = Path(__file__).resolve().parents[1]

RESULTS_CSV = (
    PROJECT_ROOT
    / "data"
    / "experiments"
    / "ocr_enhancement"
    / "results"
    / "enhancement_results.csv"
)

MANIFEST_PATH = (
    PROJECT_ROOT
    / "experiments"
    / "datasets"
    / "ocr_benchmark_v2"
    / "manifest.json"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "data"
    / "experiments"
    / "ocr_enhancement"
    / "analysis"
)

CONDITIONS = [
    "control",
    "contrast",
    "denoise",
    "sharpen",
    "upscale",
]

CATEGORIES = [
    "combined",
    "gaussian_blur",
    "gaussian_noise",
    "low_contrast",
    "low_resolution",
]


def load_manifest():
    """Load reference text using sample ID and category."""

    if not MANIFEST_PATH.is_file():
        raise FileNotFoundError(
            f"Manifest not found: {MANIFEST_PATH}"
        )

    with MANIFEST_PATH.open("r", encoding="utf-8") as file:
        manifest = json.load(file)

    samples = manifest.get("samples")

    if not isinstance(samples, list):
        raise ValueError("Manifest must contain a samples list.")

    references = {}

    for sample in samples:
        sample_id = sample["sample_id"]
        category = sample["category"]
        reference_text = sample["reference_text"]

        key = (sample_id, category)

        if key in references:
            raise ValueError(
                f"Duplicate manifest entry: {key}"
            )

        if not isinstance(reference_text, str) or not reference_text.strip():
            raise ValueError(
                f"Invalid reference text for {key}"
            )

        references[key] = reference_text

    print(f"Loaded {len(references)} manifest references.")

    return references


def load_results():
    """Load the experiment CSV."""

    if not RESULTS_CSV.is_file():
        raise FileNotFoundError(
            f"Results CSV not found: {RESULTS_CSV}"
        )

    with RESULTS_CSV.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:
        reader = csv.DictReader(file)
        rows = list(reader)

    if len(rows) != 625:
        raise ValueError(
            f"Expected 625 result rows, found {len(rows)}."
        )

    required_fields = {
        "sample_id",
        "category",
        "condition",
        "ocr_status",
        "recognized_text",
        "cer",
        "wer",
        "enhancement_status",
        "ocr_error",
    }

    if not reader.fieldnames:
        raise ValueError("CSV has no header.")

    missing_fields = required_fields - set(reader.fieldnames)

    if missing_fields:
        raise ValueError(
            f"Missing CSV columns: {sorted(missing_fields)}"
        )

    seen = set()

    for row in rows:
        key = (
            row["sample_id"],
            row["category"],
            row["condition"],
        )

        if key in seen:
            raise ValueError(
                f"Duplicate result row: {key}"
            )

        seen.add(key)

        if row["condition"] not in CONDITIONS:
            raise ValueError(
                f"Unexpected condition: {row['condition']}"
            )

        try:
            row["cer"] = float(row["cer"])
            row["wer"] = float(row["wer"])
        except (TypeError, ValueError):
            raise ValueError(
                f"Invalid CER/WER values for {key}"
            )

        if not 0 <= row["cer"] <= 1:
            raise ValueError(f"CER outside expected range: {key}")

        if not 0 <= row["wer"] <= 1:
            raise ValueError(f"WER outside expected range: {key}")

    print(f"Loaded {len(rows)} experiment results.")

    return rows


def edit_distance(reference, hypothesis):
    """Calculate Levenshtein edit distance."""

    previous = list(range(len(hypothesis) + 1))

    for i, ref_char in enumerate(reference, start=1):
        current = [i]

        for j, hyp_char in enumerate(hypothesis, start=1):
            insertion = current[j - 1] + 1
            deletion = previous[j] + 1
            substitution = previous[j - 1] + (
                ref_char != hyp_char
            )

            current.append(
                min(insertion, deletion, substitution)
            )

        previous = current

    return previous[-1]


def corpus_metrics(rows, references):
    """Calculate aggregate corpus CER and WER."""

    total_char_errors = 0
    total_reference_chars = 0

    total_word_errors = 0
    total_reference_words = 0

    for row in rows:
        key = (row["sample_id"], row["category"])

        reference = references[key]
        hypothesis = row["recognized_text"] or ""

        total_char_errors += edit_distance(
            reference,
            hypothesis
        )

        reference_words = reference.split()
        hypothesis_words = hypothesis.split()

        total_word_errors += edit_distance(
            reference_words,
            hypothesis_words
        )

        total_reference_chars += len(reference)
        total_reference_words += len(reference_words)

    if total_reference_chars == 0 or total_reference_words == 0:
        raise ValueError("Reference corpus is empty.")

    return {
        "corpus_cer": (
            total_char_errors / total_reference_chars
        ),
        "corpus_wer": (
            total_word_errors / total_reference_words
        ),
    }


def mean(values):
    if not values:
        return 0.0

    return sum(values) / len(values)


def group_rows(rows):
    """Group results by condition and category."""

    grouped = defaultdict(list)

    for row in rows:
        grouped[row["condition"]].append(row)

    category_grouped = defaultdict(list)

    for row in rows:
        category_grouped[
            (row["category"], row["condition"])
        ].append(row)

    return grouped, category_grouped


def build_summary(rows, references):
    """Build overall and category-wise summary records."""

    grouped, category_grouped = group_rows(rows)

    summary = []

    for condition in CONDITIONS:
        condition_rows = grouped[condition]

        metrics = corpus_metrics(
            condition_rows,
            references
        )

        failures = sum(
            row["ocr_status"] != "success"
            for row in condition_rows
        )

        exact_matches = sum(
            row["cer"] == 0 and row["wer"] == 0
            for row in condition_rows
        )

        summary.append({
            "scope": "overall",
            "category": "all",
            "condition": condition,
            "sample_count": len(condition_rows),
            "mean_cer": mean(
                [row["cer"] for row in condition_rows]
            ),
            "mean_wer": mean(
                [row["wer"] for row in condition_rows]
            ),
            "corpus_cer": metrics["corpus_cer"],
            "corpus_wer": metrics["corpus_wer"],
            "exact_matches": exact_matches,
            "ocr_failures": failures,
        })

    for category in CATEGORIES:
        for condition in CONDITIONS:
            category_rows = category_grouped[
                (category, condition)
            ]

            if not category_rows:
                raise ValueError(
                    f"No results for {category}/{condition}"
                )

            metrics = corpus_metrics(
                category_rows,
                references
            )

            failures = sum(
                row["ocr_status"] != "success"
                for row in category_rows
            )

            exact_matches = sum(
                row["cer"] == 0 and row["wer"] == 0
                for row in category_rows
            )

            summary.append({
                "scope": "category",
                "category": category,
                "condition": condition,
                "sample_count": len(category_rows),
                "mean_cer": mean(
                    [row["cer"] for row in category_rows]
                ),
                "mean_wer": mean(
                    [row["wer"] for row in category_rows]
                ),
                "corpus_cer": metrics["corpus_cer"],
                "corpus_wer": metrics["corpus_wer"],
                "exact_matches": exact_matches,
                "ocr_failures": failures,
            })

    return summary


def build_paired_analysis(rows):
    """Compare every enhancement against its matching control."""

    lookup = {}

    for row in rows:
        key = (
            row["sample_id"],
            row["category"],
            row["condition"],
        )

        lookup[key] = row

    impact = {}

    for method in CONDITIONS:
        if method == "control":
            continue

        improved = 0
        unchanged = 0
        worsened = 0

        cer_changes = []
        wer_changes = []

        for row in rows:
            if row["condition"] != method:
                continue

            key = (
                row["sample_id"],
                row["category"],
                "control",
            )

            control = lookup[key]

            cer_change = control["cer"] - row["cer"]
            wer_change = control["wer"] - row["wer"]

            cer_changes.append(cer_change)
            wer_changes.append(wer_change)

            if cer_change > 0:
                improved += 1
            elif cer_change < 0:
                worsened += 1
            else:
                unchanged += 1

        impact[method] = {
            "improved": improved,
            "unchanged": unchanged,
            "worsened": worsened,
            "mean_cer_change": mean(cer_changes),
            "mean_wer_change": mean(wer_changes),
        }

    return impact


def save_csv(path, fieldnames, rows):
    """Write CSV output."""

    with path.open(
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(rows)



def save_failure_report(rows):
    """Save failed OCR and enhancement cases."""

    failures = [
        row for row in rows
        if (
            row["ocr_status"] != "success"
            or row["enhancement_status"] == "failed"
        )
    ]

    fields = [
        "sample_id",
        "category",
        "condition",
        "image_path",
        "enhancement_status",
        "enhancement_error",
        "ocr_status",
        "recognized_text",
        "confidence",
        "cer",
        "wer",
        "ocr_error",
        "engine",
        "engine_version",
    ]

    save_csv(
        OUTPUT_DIR / "failure_analysis.csv",
        fields,
        failures
    )

    return failures



def create_comparison_chart(summary, metric, filename, title):
    """Create an overall comparison bar chart."""

    overall = [
        row for row in summary
        if row["scope"] == "overall"
    ]

    values = [
        row[metric] * 100
        for row in overall
    ]

    labels = [
        row["condition"].capitalize()
        for row in overall
    ]

    plt.figure(figsize=(10, 6))

    bars = plt.bar(labels, values)

    plt.title(title)
    plt.ylabel("Error rate (%)")
    plt.xlabel("OCR condition")
    plt.grid(axis="y", alpha=0.3)

    for bar, value in zip(bars, values):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{value:.3f}%",
            ha="center",
            va="bottom",
            fontsize=9
        )

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / filename, dpi=160)
    plt.close()


def create_heatmap(summary):
    """Create category versus condition CER heatmap."""

    matrix = []

    for category in CATEGORIES:
        values = []

        for condition in CONDITIONS:
            row = next(
                item for item in summary
                if (
                    item["scope"] == "category"
                    and item["category"] == category
                    and item["condition"] == condition
                )
            )

            values.append(row["mean_cer"] * 100)

        matrix.append(values)

    plt.figure(figsize=(11, 6))

    image = plt.imshow(
        matrix,
        aspect="auto",
        cmap="YlOrRd"
    )

    plt.colorbar(
        image,
        label="Mean sample CER (%)"
    )

    plt.xticks(
        range(len(CONDITIONS)),
        [item.capitalize() for item in CONDITIONS]
    )

    plt.yticks(
        range(len(CATEGORIES)),
        CATEGORIES
    )

    plt.title("OCR CER by degradation category and condition")
    plt.xlabel("OCR condition")
    plt.ylabel("Image degradation category")

    for i, row in enumerate(matrix):
        for j, value in enumerate(row):
            plt.text(
                j,
                i,
                f"{value:.2f}",
                ha="center",
                va="center",
                fontsize=9
            )

    plt.tight_layout()
    plt.savefig(
        OUTPUT_DIR / "category_heatmap.png",
        dpi=160
    )
    plt.close()


def create_impact_chart(impact):
    """Visualize paired CER outcomes."""

    methods = list(impact.keys())

    improved = [
        impact[method]["improved"]
        for method in methods
    ]

    unchanged = [
        impact[method]["unchanged"]
        for method in methods
    ]

    worsened = [
        impact[method]["worsened"]
        for method in methods
    ]

    plt.figure(figsize=(10, 6))

    positions = range(len(methods))

    plt.bar(
        positions,
        improved,
        label="Improved"
    )

    plt.bar(
        positions,
        unchanged,
        bottom=improved,
        label="Unchanged"
    )

    bottoms = [
        improved[i] + unchanged[i]
        for i in range(len(methods))
    ]

    plt.bar(
        positions,
        worsened,
        bottom=bottoms,
        label="Worsened"
    )

    plt.xticks(
        list(positions),
        [method.capitalize() for method in methods]
    )

    plt.ylabel("Number of paired samples")
    plt.title("CER changes compared with control")
    plt.legend()
    plt.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    plt.savefig(
        OUTPUT_DIR / "enhancement_impact.png",
        dpi=160
    )
    plt.close()


def write_report(summary, impact, failures):
    """Write human-readable experiment report."""

    report_path = OUTPUT_DIR / "analysis_report.txt"

    with report_path.open(
        "w",
        encoding="utf-8"
    ) as file:

        file.write("SCRIBE AI - OCR ENHANCEMENT ANALYSIS\n")
        file.write("=" * 65 + "\n\n")

        file.write("OVERALL RESULTS\n")
        file.write("-" * 65 + "\n")

        overall = [
            row for row in summary
            if row["scope"] == "overall"
        ]

        for row in overall:
            file.write(
                f"\n{row['condition'].upper()}\n"
            )

            file.write(
                f"Mean sample CER: {row['mean_cer'] * 100:.4f}%\n"
            )

            file.write(
                f"Mean sample WER: {row['mean_wer'] * 100:.4f}%\n"
            )

            file.write(
                f"Corpus CER: {row['corpus_cer'] * 100:.4f}%\n"
            )

            file.write(
                f"Corpus WER: {row['corpus_wer'] * 100:.4f}%\n"
            )

            file.write(
                f"Exact matches: {row['exact_matches']}/125\n"
            )

            file.write(
                f"OCR failures: {row['ocr_failures']}\n"
            )

        file.write("\n\nPAIRED IMPROVEMENT ANALYSIS\n")
        file.write("-" * 65 + "\n")

        for method, values in impact.items():
            file.write(f"\n{method.upper()}\n")

            file.write(
                f"Improved samples: {values['improved']}\n"
            )

            file.write(
                f"Unchanged samples: {values['unchanged']}\n"
            )

            file.write(
                f"Worsened samples: {values['worsened']}\n"
            )

            file.write(
                "Mean CER improvement: "
                f"{values['mean_cer_change'] * 100:.4f} percentage points\n"
            )

            file.write(
                "Mean WER improvement: "
                f"{values['mean_wer_change'] * 100:.4f} percentage points\n"
            )

        file.write("\n\nFAILURE ANALYSIS\n")
        file.write("-" * 65 + "\n")

        file.write(
            f"Total failed cases: {len(failures)}\n"
        )

        for row in failures:
            file.write(
                f"\n{row['sample_id']} | "
                f"{row['category']} | "
                f"{row['condition']}\n"
            )

            file.write(
                f"OCR status: {row['ocr_status']}\n"
            )

            file.write(
                f"OCR error: {row['ocr_error']}\n"
            )

        file.write("\n\nINTERPRETATION NOTES\n")
        file.write("-" * 65 + "\n")

        file.write(
            "Lower CER and WER indicate better recognition accuracy.\n"
        )

        file.write(
            "Mean sample error rates and corpus error rates are "
            "different measurements and should not be confused.\n"
        )

        file.write(
            "Paired improvements compare each enhanced sample "
            "against its matching control sample.\n"
        )

        file.write(
            "These findings apply to the current synthetic benchmark "
            "and should not be generalized to real handwriting "
            "without additional testing.\n"
        )

    print(f"Report saved: {report_path}")


def main():
    print("\nSCRIBE AI OCR ANALYZER")
    print("=" * 55)

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    references = load_manifest()
    rows = load_results()

    for row in rows:
        key = (row["sample_id"], row["category"])

        if key not in references:
            raise ValueError(
                f"No manifest reference for result: {key}"
            )

    print("\nCalculating metrics...")

    summary = build_summary(
        rows,
        references
    )

    impact = build_paired_analysis(rows)

    failures = save_failure_report(rows)

    summary_fields = [
        "scope",
        "category",
        "condition",
        "sample_count",
        "mean_cer",
        "mean_wer",
        "corpus_cer",
        "corpus_wer",
        "exact_matches",
        "ocr_failures",
    ]

    save_csv(
        OUTPUT_DIR / "analysis_summary.csv",
        summary_fields,
        summary
    )

    print("Creating charts...")

    create_comparison_chart(
        summary,
        "mean_cer",
        "cer_comparison.png",
        "Mean Sample Character Error Rate"
    )

    create_comparison_chart(
        summary,
        "mean_wer",
        "wer_comparison.png",
        "Mean Sample Word Error Rate"
    )

    create_heatmap(summary)
    create_impact_chart(impact)

    write_report(
        summary,
        impact,
        failures
    )

    print("\nANALYSIS COMPLETED")
    print("=" * 55)
    print(f"Results analyzed: {len(rows)}")
    print(f"Failed OCR cases: {len(failures)}")
    print(f"Output folder: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
