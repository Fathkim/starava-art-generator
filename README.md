# Starava Art Generator

Starava Art Generator adalah proyek berbasis Python yang menggunakan **Genetic Algorithm (GA)** untuk menghasilkan rute lari berdasarkan bentuk gambar yang dimasukkan pengguna.

Rute yang dihasilkan disesuaikan dengan jaringan jalan di dunia nyata menggunakan data OpenStreetMap.

Tujuan proyek ini adalah menghasilkan rute lari yang menyerupai bentuk silhouette gambar dengan mempertimbangkan kemiripan bentuk dan panjang rute.

## Gambaran Umum Proyek

Sistem memproses gambar silhouette, mengambil titik-titik kontur, memetakan titik tersebut ke jaringan jalan, kemudian menggunakan Genetic Algorithm untuk mengoptimalkan rute.

## Fitur

- Pengolahan gambar dan ekstraksi kontur silhouette.
- Normalisasi titik-titik silhouette.
- Pengambilan jaringan jalan menggunakan OpenStreetMap.
- Pemetaan titik target ke kandidat node jalan.
- Pembuatan rute menggunakan algoritma Shortest Path.
- Optimasi rute menggunakan Genetic Algorithm.
- Evaluasi fitness menggunakan Symmetric Chamfer Distance dan panjang rute.
- Visualisasi rute terbaik pada peta interaktif.
- Pemrosesan awal dataset silhouette secara batch.

## Genetic Algorithm

Genetic Algorithm dalam proyek ini terdiri dari beberapa tahapan:

1. Initial Population Generation
2. Fitness Evaluation
3. Tournament Selection
4. Crossover
5. Mutation
6. Elitism
7. Generation Tracking

Fungsi fitness mempertimbangkan dua komponen utama:

- **Shape Error:** Mengukur perbedaan bentuk antara silhouette target dan rute yang dihasilkan.
- **Distance Ratio:** Membandingkan panjang rute hasil optimasi dengan panjang baseline route.

Optimasi bertujuan menghasilkan rute dengan kemiripan bentuk yang baik dan jarak yang lebih pendek.

## Dataset

Proyek ini menggunakan dataset yang terdiri dari 100 gambar silhouette yang dibagi menjadi lima kategori:

- Animals
- Vehicles
- Nature
- Objects
- Symbols

Dataset digunakan untuk pengolahan gambar, ekstraksi kontur, dan eksperimen pemrosesan data secara batch.

## Teknologi yang Digunakan

- Python
- NumPy
- OpenCV
- Matplotlib
- OSMnx
- NetworkX
- Scikit-learn
- Folium
- OpenStreetMap

## Struktur Proyek

```text
starava-art-generator/
├── dataset/
├── image/
├── outputs/
├── src/
├── requirements.txt
├── dataset_files.txt
├── .gitignore
└── README.md
```

## Instalasi

Clone repository:

```bash
git clone https://github.com/USERNAME/starava-art-generator.git
cd starava-art-generator
```

Buat virtual environment:

```bash
python3 -m venv .venv
```

Aktifkan virtual environment:

**macOS / Linux**

```bash
source .venv/bin/activate
```

Instal seluruh library yang dibutuhkan:

```bash
pip install -r requirements.txt
```

## Menjalankan Program

Untuk menjalankan Genetic Algorithm:

```bash
python src/ga_runner.py
```

Untuk menampilkan rute terbaik pada peta:

```bash
python src/visualize_best_route.py
```

Hasil visualisasi akan disimpan di:

```text
outputs/ga_best_route_map.html
```

Buka file tersebut menggunakan browser untuk melihat rute hasil optimasi.

## Status Pengembangan

Fitur yang telah dikembangkan:

- Pengolahan gambar silhouette.
- Pemrosesan awal dataset 100 gambar.
- Pengolahan jaringan jalan.
- Pembuatan kandidat node jalan.
- Pembuatan baseline route.
- Implementasi Genetic Algorithm.
- Evaluasi fitness.
- Optimasi rute secara multi-generasi.
- Penyimpanan hasil optimasi.
- Visualisasi rute terbaik menggunakan peta interaktif.

Proyek ini masih dalam tahap pengembangan. Pengujian Genetic Algorithm terhadap seluruh dataset dan pengembangan aplikasi web merupakan bagian dari tahap berikutnya.

## Hasil Eksperimen

Pada pengujian awal, Genetic Algorithm berhasil dijalankan dengan konfigurasi:

| Parameter | Nilai |
|---|---:|
| Population Size | 30 |
| Generations | 10 |
| Elite Count | 2 |
| Crossover Rate | 0.8 |
| Mutation Rate | 0.01 |
| Tournament Size | 3 |

Hasil terbaik dari pengujian awal:

| Parameter | Hasil |
|---|---:|
| Best Fitness | 0.941731 |
| Shape Error | 0.016286 |
| Route Distance | 13.61 km |
| Generation Found | 9 |

Hasil eksperimen tersimpan di folder `outputs/`.

---

**Starava Art Generator** dikembangkan sebagai proyek akademik untuk menerapkan Genetic Algorithm dalam optimasi rute berbasis bentuk gambar.