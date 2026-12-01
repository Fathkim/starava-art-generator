import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# Menentukan lokasi folder project
BASE_DIR = Path(__file__).resolve().parent.parent

# Membaca koordinat contour
points_path = BASE_DIR / "outputs" / "contour_points.npy"

points = np.load(points_path)

# Mengambil nilai maksimum koordinat X dan Y
max_x = np.max(points[:, 0])
max_y = np.max(points[:, 1])

# Normalisasi koordinat
normalized_points = points.astype(float)

normalized_points[:, 0] = normalized_points[:, 0] / max_x
normalized_points[:, 1] = normalized_points[:, 1] / max_y

# Menampilkan informasi koordinat
print("Jumlah titik:", len(normalized_points))

print("\n10 koordinat sebelum normalisasi:")
print(points[:10])

print("\n10 koordinat setelah normalisasi:")
print(normalized_points[:10])

# Menyimpan hasil normalisasi
output_path = BASE_DIR / "outputs" / "normalized_points.npy"

np.save(output_path, normalized_points)

print("\nKoordinat normalisasi berhasil disimpan!")
print("Lokasi:", output_path)

# Visualisasi koordinat
plt.figure(figsize=(8, 8))

plt.scatter(
    normalized_points[:, 0],
    normalized_points[:, 1],
    s=15
)

plt.title("Normalized Contour Points")
plt.xlabel("X")
plt.ylabel("Y")

plt.xlim(0, 1)
plt.ylim(1, 0)

plt.axis("equal")
plt.grid(True)

plt.show()