# Starava Art Generator

Starava Art Generator adalah aplikasi berbasis Python yang menggunakan **Genetic Algorithm (GA)** untuk mengubah gambar silhouette menjadi rute lari pada jaringan jalan nyata.

Aplikasi ini memproses gambar yang diunggah pengguna, mengekstraksi bentuk silhouette, memetakannya ke jaringan jalan OpenStreetMap, kemudian mengoptimalkan rute menggunakan Genetic Algorithm.

Hasil optimasi ditampilkan dalam bentuk peta interaktif dan dapat diunduh dalam format GPX.

## Fitur Utama

- Upload gambar silhouette berformat PNG, JPG, dan JPEG.
- Batas ukuran file upload maksimal 8 MB.
- Ekstraksi dan normalisasi titik kontur gambar menggunakan OpenCV.
- Pemetaan titik silhouette ke jaringan jalan OpenStreetMap.
- Pembuatan baseline route menggunakan Shortest Path.
- Optimasi rute menggunakan Genetic Algorithm.
- Evaluasi fitness berdasarkan kemiripan bentuk dan panjang rute.
- Progress pemrosesan Genetic Algorithm secara real-time.
- Visualisasi rute pada peta interaktif menggunakan Folium.
- Download hasil rute dalam format GPX.
- Eksperimen batch menggunakan 100 gambar silhouette.

## Cara Kerja Sistem

Sistem memiliki tahapan pemrosesan sebagai berikut:

1. Pengguna mengunggah gambar silhouette.
2. Sistem melakukan preprocessing dan ekstraksi kontur gambar.
3. Titik kontur dinormalisasi menjadi 100 titik.
4. Titik target dipetakan ke kandidat node pada jaringan jalan.
5. Sistem menghasilkan baseline route.
6. Genetic Algorithm membentuk populasi awal dan melakukan optimasi.
7. Setiap individu dievaluasi berdasarkan fitness.
8. Proses seleksi, crossover, mutation, dan elitism dilakukan selama beberapa generasi.
9. Sistem menyimpan rute terbaik dan menampilkannya pada peta interaktif.
10. Pengguna dapat mengunduh rute dalam format GPX.

## Genetic Algorithm

Genetic Algorithm yang digunakan terdiri dari beberapa tahapan:

1. Initial Population Generation
2. Fitness Evaluation
3. Tournament Selection
4. Crossover
5. Mutation
6. Elitism
7. Generation Tracking

### Fitness Function

Fitness mempertimbangkan dua komponen utama:

- **Shape Error:** Mengukur perbedaan bentuk antara silhouette target dan rute yang dihasilkan menggunakan Symmetric Chamfer Distance.
- **Distance Ratio:** Membandingkan panjang rute hasil optimasi dengan panjang baseline route.

Fungsi fitness yang digunakan:

$$
Fitness = \frac{1}{1 + ShapeError + (Weight \times DistanceRatio)}
$$

Nilai fitness yang lebih tinggi menunjukkan hasil evaluasi yang lebih baik berdasarkan kombinasi kedua komponen tersebut.

Konfigurasi bobot utama yang digunakan dalam eksperimen adalah `0.02`.

## Dataset

Dataset yang digunakan terdiri dari 100 gambar silhouette yang dibagi menjadi lima kategori:

| Kategori | Jumlah |
|---|---:|
| Animals | 25 |
| Vehicles | 20 |
| Nature | 20 |
| Objects | 20 |
| Symbols | 15 |
| **Total** | **100** |

Setiap gambar diproses menjadi 100 titik kontur yang digunakan sebagai target optimasi.

Dataset digunakan untuk eksperimen batch Genetic Algorithm, sedangkan aplikasi web juga memungkinkan pengguna mengunggah gambar silhouette sendiri di luar dataset tersebut.

## Hasil Eksperimen

Eksperimen utama dilakukan terhadap 100 gambar silhouette menggunakan konfigurasi berikut:

| Parameter | Nilai |
|---|---:|
| Population Size | 30 |
| Generations | 100 |
| Elite Count | 2 |
| Crossover Rate | 0.8 |
| Mutation Rate | 0.01 |
| Tournament Size | 3 |
| Distance Weight | 0.02 |
| Random Seed | 42 |

### Hasil Rata-rata

| Parameter | Hasil |
|---|---:|
| Average Best Fitness | 0.970433 |
| Average Shape Error | 0.015952 |
| Average Baseline Distance | 16.66 km |
| Average Optimized Distance | 12.04 km |
| Average Distance Reduction | 27.71% |

Hasil eksperimen menunjukkan bahwa Genetic Algorithm berhasil mengurangi panjang rute rata-rata sebesar 27.71% dibandingkan baseline route.

Nilai tersebut merupakan rata-rata dari 100 sampel, bukan hasil dari satu gambar.

### Konfigurasi Aplikasi Web

Untuk menjaga waktu pemrosesan saat pengguna mengunggah gambar, aplikasi web menggunakan 30 generasi Genetic Algorithm.

Konfigurasi ini berbeda dari eksperimen batch utama yang menggunakan 100 generasi.

## Teknologi yang Digunakan

- **Python** — Bahasa pemrograman utama.
- **Flask** — Framework aplikasi web.
- **NumPy** — Operasi numerik dan pengolahan array.
- **OpenCV** — Image processing dan ekstraksi kontur.
- **Matplotlib** — Visualisasi hasil eksperimen.
- **OSMnx** — Pengolahan jaringan jalan OpenStreetMap.
- **NetworkX** — Analisis graph dan shortest path.
- **Scikit-learn** — Perhitungan jarak dan pemrosesan data.
- **Folium** — Visualisasi peta interaktif.
- **OpenStreetMap** — Sumber data jaringan jalan.

## Struktur Proyek

```text
starava-art-generator/
├── dataset/
│   ├── raw/
│   ├── silhouettes/
│   └── processed/
├── image/
├── outputs/
│   └── road_network.graphml
├── src/
│   ├── batch_ga_runner.py
│   ├── image_processing.py
│   ├── fitness_evaluator.py
│   ├── initial_population.py
│   ├── route_generator.py
│   └── ...
├── static/
│   └── css/
│       └── style.css
├── templates/
│   └── index.html
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

Beberapa folder di `outputs/` dan `static/` dibuat otomatis ketika aplikasi atau eksperimen dijalankan, sehingga tidak seluruh hasil pemrosesan disimpan di repository.

## Instalasi

Clone repository:

```bash
git clone https://github.com/Fathkim/starava-art-generator.git
cd starava-art-generator
```

Buat virtual environment:

```bash
python3 -m venv .venv
```

Aktifkan virtual environment.

**macOS / Linux**

```bash
source .venv/bin/activate
```

Instal seluruh dependency:

```bash
pip install -r requirements.txt
```

Pastikan file jaringan jalan berikut tersedia:

```text
outputs/road_network.graphml
```

File tersebut merupakan jaringan jalan yang digunakan aplikasi untuk menghasilkan rute.

## Menjalankan Aplikasi Web

Jalankan aplikasi Flask:

```bash
python app.py
```

Buka browser dan akses:

```text
http://127.0.0.1:5000
```

Pilih gambar silhouette, kemudian tekan tombol **Generate Running Route**.

Sistem akan melakukan preprocessing gambar dan menjalankan Genetic Algorithm. Progress pemrosesan serta hasil evaluasi akan ditampilkan pada halaman aplikasi.

Setelah selesai, pengguna dapat melihat rute pada peta interaktif dan mengunduh hasilnya dalam format GPX.

## Menjalankan Eksperimen Batch

Untuk menjalankan eksperimen Genetic Algorithm terhadap dataset:

```bash
python src/batch_ga_runner.py
```

Eksperimen ini menggunakan dataset yang sudah diproses dan menghasilkan evaluasi untuk 100 gambar silhouette.

Hasil eksperimen disimpan di folder:

```text
outputs/batch_ga_weight_002/
```

Folder tersebut berisi hasil optimasi, riwayat generasi, ringkasan hasil batch, dan visualisasi sampel.

## Pengujian Aplikasi

Pengujian aplikasi mencakup:

- Pengujian upload gambar dengan format yang didukung.
- Pengujian penolakan format file yang tidak didukung.
- Pengujian batas ukuran upload maksimal 8 MB.
- Pengujian file gambar yang rusak atau tidak dapat dibaca.
- Pengujian gambar kosong tanpa kontur silhouette.
- Pengujian pemrosesan Genetic Algorithm.
- Pengujian visualisasi rute pada peta.
- Pengujian download dan pembacaan file GPX.

Pengujian validasi format, ukuran, gambar rusak, dan gambar tanpa kontur telah berhasil dilakukan.

## Batasan Sistem

- Jaringan jalan yang digunakan saat ini merupakan jaringan yang sudah disiapkan sebelumnya untuk wilayah Bandung.
- Rute hanya dapat dibentuk melalui jaringan jalan yang tersedia dalam graph.
- Hasil rute merupakan pendekatan bentuk silhouette menggunakan jaringan jalan nyata, sehingga tidak selalu identik dengan gambar target.
- Aplikasi belum menggunakan lokasi GPS pengguna secara langsung.

---

**Starava Art Generator** dikembangkan sebagai proyek akademik untuk menerapkan Genetic Algorithm dalam optimasi rute berbasis bentuk gambar.