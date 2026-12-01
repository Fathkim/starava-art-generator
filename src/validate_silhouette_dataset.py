
import cv2
import hashlib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "dataset" / "silhouettes"

EXPECTED_SIZE = (256, 256)


def validate_dataset():
    image_files = sorted(DATASET_DIR.glob("*.png"))

    total_images = len(image_files)
    valid_images = 0
    invalid_images = []
    wrong_size_images = []
    empty_images = []
    duplicate_images = []
    hashes = set()

    print("=" * 50)
    print("SILHOUETTE DATASET VALIDATION")
    print("=" * 50)
    print(f"Dataset folder : {DATASET_DIR}")
    print(f"Total images  : {total_images}")
    print()

    for image_path in image_files:
        image = cv2.imread(str(image_path), cv2.IMREAD_GRAYSCALE)

        if image is None:
            invalid_images.append(image_path.name)
            continue

        height, width = image.shape

        if (width, height) != EXPECTED_SIZE:
            wrong_size_images.append(
                f"{image_path.name} ({width}x{height})"
            )

        if cv2.countNonZero(image) == 0:
            empty_images.append(image_path.name)

        image_hash = hashlib.md5(image.tobytes()).hexdigest()

        if image_hash in hashes:
            duplicate_images.append(image_path.name)
        else:
            hashes.add(image_hash)

        valid_images += 1

    print(f"Readable images : {valid_images}/{total_images}")
    print()

    print("RESOLUTION CHECK")
    if wrong_size_images:
        for image in wrong_size_images:
            print(f"[FAIL] {image}")
    else:
        print("[PASS] All images are 256x256")

    print()

    print("EMPTY IMAGE CHECK")
    if empty_images:
        for image in empty_images:
            print(f"[FAIL] {image}")
    else:
        print("[PASS] No empty images")

    print()

    print("DUPLICATE CHECK")
    if duplicate_images:
        for image in duplicate_images:
            print(f"[FAIL] Duplicate: {image}")
    else:
        print("[PASS] No duplicate images")

    print()

    print("READABILITY CHECK")
    if invalid_images:
        for image in invalid_images:
            print(f"[FAIL] Cannot read: {image}")
    else:
        print("[PASS] All images readable")

    print()
    print("=" * 50)

    if (
        total_images == 100
        and not invalid_images
        and not wrong_size_images
        and not empty_images
        and not duplicate_images
    ):
        print("RESULT: DATASET VALID")
    else:
        print("RESULT: DATASET NEEDS REVIEW")

    print("=" * 50)


if __name__ == "__main__":
    validate_dataset()
