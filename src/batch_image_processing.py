
import cv2
import numpy as np
import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_DIR = BASE_DIR / "dataset" / "silhouettes"

OUTPUT_DIR = BASE_DIR / "dataset" / "processed" / "batch_contours"
POINTS_DIR = OUTPUT_DIR / "points"
PREVIEWS_DIR = OUTPUT_DIR / "previews"

NUM_POINTS = 100


def sample_contour(contour, num_points=100):
    contour = contour.reshape(-1, 2).astype(np.float32)

    # Menutup contour dengan menghubungkan titik terakhir
    # kembali ke titik pertama
    contour = np.vstack([contour, contour[0]])

    # Menghitung jarak antar titik
    distances = np.sqrt(
        np.sum(np.diff(contour, axis=0) ** 2, axis=1)
    )

    # Menghitung cumulative distance
    cumulative_distances = np.insert(
        np.cumsum(distances), 0, 0
    )

    total_length = cumulative_distances[-1]

    if total_length == 0:
        return None

    # Menentukan 100 posisi sampling secara merata
    target_distances = np.linspace(
        0, total_length, num_points, endpoint=False
    )

    sampled_points = []

    for target in target_distances:
        index = np.searchsorted(cumulative_distances, target)

        if index == 0:
            point = contour[0]

        elif index >= len(contour):
            point = contour[-1]

        else:
            start = contour[index - 1]
            end = contour[index]

            segment_length = (
                cumulative_distances[index]
                - cumulative_distances[index - 1]
            )

            if segment_length == 0:
                point = start

            else:
                ratio = (
                    target - cumulative_distances[index - 1]
                ) / segment_length

                point = start + ratio * (end - start)

        sampled_points.append(point)

    return np.array(sampled_points, dtype=np.float32)


def process_image(image_path):
    image = cv2.imread(str(image_path), cv2.IMREAD_GRAYSCALE)

    if image is None:
        return None, "Image unreadable"

    # Silhouette hitam pada background putih
    _, binary = cv2.threshold(
        image, 127, 255, cv2.THRESH_BINARY_INV
    )

    contours, _ = cv2.findContours(
        binary,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_NONE
    )

    if not contours:
        return None, "Contour not found"

    # Mengambil contour terbesar
    largest_contour = max(contours, key=cv2.contourArea)

    # Sampling tepat 100 titik
    sampled_points = sample_contour(
        largest_contour, NUM_POINTS
    )

    if sampled_points is None:
        return None, "Invalid contour"

    # Normalisasi koordinat ke rentang 0-1
    height, width = image.shape

    normalized_points = sampled_points.copy()

    normalized_points[:, 0] /= (width - 1)
    normalized_points[:, 1] /= (height - 1)

    # Membuat preview contour
    preview = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)

    cv2.drawContours(
        preview,
        [largest_contour],
        -1,
        (0, 255, 0),
        1
    )

    for point in sampled_points.astype(int):
        cv2.circle(
            preview,
            tuple(point),
            2,
            (0, 0, 255),
            -1
        )

    return {
        "original_points": sampled_points,
        "normalized_points": normalized_points,
        "preview": preview,
        "contour_area": cv2.contourArea(largest_contour),
        "contour_length": cv2.arcLength(largest_contour, True)
    }, "Success"


def main():
    POINTS_DIR.mkdir(parents=True, exist_ok=True)
    PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)

    image_files = sorted(DATASET_DIR.glob("*.png"))

    summary = []

    successful = 0
    failed = 0

    print("=" * 50)
    print("BATCH IMAGE PROCESSING")
    print("=" * 50)
    print("Total images:", len(image_files))
    print()

    for image_path in image_files:
        result, status = process_image(image_path)

        if result is None:
            failed += 1

            summary.append([
                image_path.name,
                status,
                0,
                0,
                0
            ])

            print(f"[FAIL] {image_path.name}: {status}")
            continue

        # Menyimpan koordinat asli
        np.save(
            POINTS_DIR / f"{image_path.stem}.npy",
            result["original_points"]
        )

        # Menyimpan koordinat normalisasi
        np.save(
            POINTS_DIR / f"{image_path.stem}_normalized.npy",
            result["normalized_points"]
        )

        # Menyimpan preview
        cv2.imwrite(
            str(PREVIEWS_DIR / f"{image_path.stem}.png"),
            result["preview"]
        )

        successful += 1

        summary.append([
            image_path.name,
            status,
            len(result["original_points"]),
            round(result["contour_area"], 2),
            round(result["contour_length"], 2)
        ])

        print(
            f"[PASS] {image_path.name} | "
            f"Points: {len(result['original_points'])}"
        )

    # Menyimpan summary CSV
    csv_path = OUTPUT_DIR / "batch_summary.csv"

    with open(csv_path, "w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow([
            "filename",
            "status",
            "number_of_points",
            "contour_area",
            "contour_length"
        ])

        writer.writerows(summary)

    print()
    print("=" * 50)
    print("BATCH PROCESSING COMPLETED")
    print("=" * 50)
    print("Successful :", successful)
    print("Failed    :", failed)
    print("Total     :", len(image_files))
    print("Summary   :", csv_path)
    print("Points   :", POINTS_DIR)
    print("Previews :", PREVIEWS_DIR)
    print("=" * 50)


if __name__ == "__main__":
    main()
