import csv
import numpy as np
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

OUTPUT_DIR = BASE_DIR / "dataset" / "processed" / "batch_contours"
POINTS_DIR = OUTPUT_DIR / "points"
PREVIEWS_DIR = OUTPUT_DIR / "previews"

SUMMARY_FILE = OUTPUT_DIR / "batch_summary.csv"

EXPECTED_IMAGES = 100
EXPECTED_POINTS = 100


def validate_dataset():
    print("=" * 50)
    print("DATASET VALIDATION")
    print("=" * 50)

    errors = []
    total_images = 0
    valid_images = 0

    with open(SUMMARY_FILE, "r") as file:
        reader = csv.DictReader(file)
        rows = list(reader)

    total_images = len(rows)

    print("Total images:", total_images)
    print()

    if total_images != EXPECTED_IMAGES:
        errors.append(
            f"Image count mismatch: {total_images}"
        )

    for row in rows:
        filename = row["filename"]
        image_name = Path(filename).stem

        original_file = POINTS_DIR / f"{image_name}.npy"
        normalized_file = POINTS_DIR / f"{image_name}_normalized.npy"
        preview_file = PREVIEWS_DIR / f"{image_name}.png"

        image_errors = []

        # Check processing status
        if row["status"] != "Success":
            image_errors.append("Processing status is not Success")

        # Check original points
        if not original_file.exists():
            image_errors.append("Original points missing")

        # Check normalized points
        if not normalized_file.exists():
            image_errors.append("Normalized points missing")

        # Check preview
        if not preview_file.exists():
            image_errors.append("Preview missing")

        if original_file.exists() and normalized_file.exists():

            original_points = np.load(original_file)
            normalized_points = np.load(normalized_file)

            # Check shape
            if original_points.shape != (EXPECTED_POINTS, 2):
                image_errors.append(
                    f"Invalid original shape: {original_points.shape}"
                )

            if normalized_points.shape != (EXPECTED_POINTS, 2):
                image_errors.append(
                    f"Invalid normalized shape: {normalized_points.shape}"
                )

            # Check normalized range
            if normalized_points.min() < 0 or normalized_points.max() > 1:
                image_errors.append(
                    "Normalized points outside range 0-1"
                )

            # Check NaN or infinity
            if not np.isfinite(original_points).all():
                image_errors.append(
                    "Original points contain invalid values"
                )

            if not np.isfinite(normalized_points).all():
                image_errors.append(
                    "Normalized points contain invalid values"
                )

        if image_errors:
            errors.append(f"{filename}: {image_errors}")

            print(f"[FAIL] {filename}")

            for error in image_errors:
                print("   -", error)

        else:
            valid_images += 1
            print(f"[PASS] {filename}")

    print()
    print("=" * 50)
    print("VALIDATION COMPLETED")
    print("=" * 50)

    print("Total images :", total_images)
    print("Valid images :", valid_images)
    print("Invalid     :", total_images - valid_images)

    if errors:
        print()
        print("VALIDATION RESULT: FAILED")

        for error in errors:
            print(error)

    else:
        print()
        print("VALIDATION RESULT: ALL DATA VALID")

    print("=" * 50)


if __name__ == "__main__":
    validate_dataset()