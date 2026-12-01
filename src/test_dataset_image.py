import cv2
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Menggunakan satu gambar dari dataset
image_path = BASE_DIR / "dataset" / "silhouettes" / "animal_001.png"

image = cv2.imread(str(image_path))

if image is None:
    print("Gambar tidak ditemukan!")
    exit()

# Grayscale
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

# Binary image
_, binary = cv2.threshold(
    gray, 127, 255, cv2.THRESH_BINARY_INV
)

# Mencari contour
contours, _ = cv2.findContours(
    binary,
    cv2.RETR_EXTERNAL,
    cv2.CHAIN_APPROX_SIMPLE
)

contour_image = image.copy()

if not contours:
    print("Contour tidak ditemukan!")
    exit()

# Contour terbesar
largest_contour = max(contours, key=cv2.contourArea)

# Koordinat contour
points = largest_contour.reshape(-1, 2)

# Sampling titik
step = max(1, len(points) // 100)
sampled_points = points[::step]

# Gambar contour
cv2.drawContours(
    contour_image,
    [largest_contour],
    -1,
    (0, 255, 0),
    2
)

# Gambar sampled points
for point in sampled_points:
    x, y = point
    cv2.circle(contour_image, (x, y), 3, (0, 0, 255), -1)

print("Nama gambar:", image_path.name)
print("Jumlah contour:", len(contours))
print("Jumlah titik contour:", len(points))
print("Jumlah titik sampling:", len(sampled_points))
print("10 koordinat pertama:")
print(sampled_points[:10])

# Visualisasi
plt.figure(figsize=(15, 5))

plt.subplot(1, 3, 1)
plt.imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
plt.title("Original Image")
plt.axis("off")

plt.subplot(1, 3, 2)
plt.imshow(binary, cmap="gray")
plt.title("Binary Image")
plt.axis("off")

plt.subplot(1, 3, 3)
plt.imshow(cv2.cvtColor(contour_image, cv2.COLOR_BGR2RGB))
plt.title("Contour + Sampled Points")
plt.axis("off")

plt.tight_layout()
plt.show()