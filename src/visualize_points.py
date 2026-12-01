import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# Menentukan lokasi folder project
BASE_DIR = Path(__file__).resolve().parent.parent

# Membaca data koordinat contour
points_path = BASE_DIR / "outputs" / "contour_points.npy"
points = np.load(points_path)

# Menampilkan informasi koordinat
print("Jumlah titik:", len(points))
print("Contoh 10 koordinat pertama:")
print(points[:10])

# Membuat visualisasi titik contour
plt.figure(figsize=(8, 8))

plt.scatter(
    points[:, 0],
    points[:, 1],
    s=10
)

plt.title("Contour Points")
plt.xlabel("X Coordinate")
plt.ylabel("Y Coordinate")

plt.gca().invert_yaxis()
plt.axis("equal")
plt.grid(True)

plt.show()