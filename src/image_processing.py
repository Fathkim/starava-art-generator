import cv2
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# Menentukan lokasi folder project
BASE_DIR = Path(__file__).resolve().parent.parent

def process_image(image_path):
    # Membaca gambar
    image = cv2.imread(str(image_path))

    if image is None:
        print("Gambar tidak ditemukan!")
        return

    # Mengubah gambar menjadi grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Mengubah gambar menjadi binary
    _, binary = cv2.threshold(
        gray, 127, 255, cv2.THRESH_BINARY_INV
    )

    # Mencari contour objek
    contours, _ = cv2.findContours(
        binary,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    # Membuat salinan gambar untuk visualisasi
    contour_image = image.copy()

    if contours:
        # Mengambil contour terbesar
        largest_contour = max(contours, key=cv2.contourArea)

        # Mengambil titik koordinat contour
        points = largest_contour.reshape(-1, 2)

        # Mengurangi jumlah titik yang diambil
        step = max(1, len(points) // 100)
        sampled_points = points[::step]

        # Menggambar contour
        cv2.drawContours(
            contour_image,
            [largest_contour],
            -1,
            (0, 255, 0),
            2
        )

        # Menggambar titik koordinat
        for point in sampled_points:
            x, y = point
            cv2.circle(contour_image, (x, y), 3, (0, 0, 255), -1)

        print("Jumlah titik contour:", len(points))
        print("Jumlah titik setelah sampling:", len(sampled_points))
        print("Contoh koordinat:")
        print(sampled_points[:10])

        # Menyimpan koordinat titik
        output_dir = BASE_DIR / "outputs"
        output_dir.mkdir(exist_ok=True)

        np.save(output_dir / "contour_points.npy", sampled_points)

        print("Koordinat berhasil disimpan!")

    # Menampilkan hasil
    plt.figure(figsize=(15, 5))

    plt.subplot(1, 2, 1)
    plt.imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
    plt.title("Original Image")
    plt.axis("off")

    plt.subplot(1, 2, 2)
    plt.imshow(cv2.cvtColor(contour_image, cv2.COLOR_BGR2RGB))
    plt.title("Contour + Sampled Points")
    plt.axis("off")

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    image_path = BASE_DIR / "image" / "test.png"
    process_image(image_path)