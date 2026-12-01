import cv2
import math
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "dataset" / "silhouettes"
OUTPUT_PATH = BASE_DIR / "dataset" / "silhouette_preview.png"

image_files = sorted(DATASET_DIR.glob("*.png"))

columns = 10
cell_size = 100
rows = math.ceil(len(image_files) / columns)

preview = 255 * (
    __import__("numpy").ones(
        (rows * cell_size, columns * cell_size, 3),
        dtype="uint8"
    )
)

for index, image_path in enumerate(image_files):
    image = cv2.imread(str(image_path), cv2.IMREAD_GRAYSCALE)

    if image is None:
        continue

    image = cv2.resize(image, (75, 75))

    row = index // columns
    col = index % columns

    x = col * cell_size
    y = row * cell_size

    preview[y + 5:y + 80, x + 12:x + 87] = cv2.cvtColor(
        image, cv2.COLOR_GRAY2BGR
    )

    label = image_path.stem.replace("_", " ")

    cv2.putText(
        preview,
        label[:15],
        (x + 3, y + 95),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.25,
        (0, 0, 0),
        1
    )

cv2.imwrite(str(OUTPUT_PATH), preview)

print(f"Total images : {len(image_files)}")
print(f"Preview saved: {OUTPUT_PATH}")
