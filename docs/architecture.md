
# Dokumen Arsitektur & Pitch Proposal Produk Data

**Mata Kuliah:** Analisis Big Data
**Nama Tim:** NUSA DATA Team
**Nama Produk Data:** NUSA DATA — Indonesia Population Analytics Dashboard
**Topik:** Analisis Distribusi dan Perubahan Populasi Indonesia Berbasis Data Spasial WorldPop
**Target Pengguna:** Peneliti, mahasiswa, perencana wilayah, dan masyarakat umum.

---

## 1. Problem Statement & Sasaran Pengguna

### 1.1 Latar Belakang Masalah

Informasi mengenai distribusi penduduk merupakan salah satu komponen penting dalam perencanaan pembangunan, penyediaan fasilitas publik, pengembangan infrastruktur, serta pengambilan kebijakan wilayah.

Indonesia memiliki wilayah geografis yang luas dengan karakteristik kepadatan penduduk yang berbeda-beda. Distribusi penduduk yang tidak merata menyebabkan kebutuhan setiap wilayah terhadap fasilitas pendidikan, kesehatan, transportasi, dan infrastruktur juga berbeda.

Data populasi dalam format raster beresolusi tinggi memiliki ukuran besar dan membutuhkan proses pengolahan khusus sebelum dapat digunakan untuk analisis interaktif.

Oleh karena itu, NUSA DATA dikembangkan sebagai dashboard analitik Big Data untuk mengolah dan menyajikan informasi distribusi populasi Indonesia secara interaktif menggunakan dataset WorldPop tahun 2010, 2015, dan 2020.

### 1.2 Target Pengguna

Target pengguna utama NUSA DATA meliputi:

1. Mahasiswa dan peneliti yang membutuhkan informasi distribusi populasi Indonesia.
2. Pemerintah dan perencana wilayah yang membutuhkan gambaran persebaran penduduk.
3. Akademisi yang melakukan penelitian mengenai perubahan populasi.
4. Masyarakat umum yang ingin memahami karakteristik persebaran penduduk Indonesia.

### 1.3 Nilai Tambah dan Wawasan Utama

NUSA DATA menyediakan beberapa kemampuan analitik:

- Mengidentifikasi wilayah dengan estimasi populasi tertinggi dan terendah.
- Membandingkan estimasi populasi tahun 2010, 2015, dan 2020.
- Menganalisis perubahan dan persentase pertumbuhan populasi.
- Menampilkan distribusi spasial populasi melalui peta interaktif.
- Mengidentifikasi wilayah dengan perubahan populasi terbesar.
- Mengunduh hasil analisis dalam format CSV.

Dashboard diharapkan membantu pengguna memahami pola distribusi populasi dan memperoleh informasi yang lebih mudah dibandingkan membaca file raster mentah.

---

## 2. Sumber Dataset dan Skala Data

| Parameter | Keterangan |
|---|---|
| Nama Dataset | Indonesia 100m Population (WorldPop) |
| Sumber | WorldPop, University of Southampton |
| URL | https://hub.worldpop.org/doi/10.5258/SOTON/WP00114 |
| Format Awal | GeoTIFF (.tif) |
| Tahun Pengamatan | 2010, 2015, 2020 |
| Ukuran Data | Sekitar 881 MB per file |
| Total Ukuran | Sekitar 2,64 GB |
| Dimensi Raster | 55.234 × 20.287 sel |
| Jumlah Sel | 1.120.532.158 sel per raster |
| Resolusi | Sekitar 100 meter |
| Tipe Data | Float32 |
| Dimensi Analisis | Temporal dan spasial |
| Unit Analisis | Estimasi jumlah penduduk per sel raster |

Dataset memiliki skala besar dengan lebih dari satu miliar posisi sel raster pada setiap tahun pengamatan.

Data akan diproses secara bertahap menggunakan windowed processing agar tidak membutuhkan pemuatan seluruh raster ke memori.

---

## 3. Diagram Arsitektur Data dan Aliran Informasi

Arsitektur NUSA DATA menggunakan pendekatan pipeline bertahap dari data mentah hingga dashboard.

```mermaid
flowchart TD
    A["Dataset WorldPop GeoTIFF<br/>2010, 2015, 2020"]
    B["Rasterio<br/>Metadata dan Windowed Processing"]
    C["Data Cleaning<br/>NoData dan Validasi"]
    D["Spatial Aggregation<br/>Batas Administrasi"]
    E["Parquet Storage<br/>Processed Dataset"]
    F["DuckDB<br/>SQL Analytics Engine"]
    G["Polars<br/>Data Transformation"]
    H["Streamlit Cache<br/>st.cache_data"]
    I["Streamlit Dashboard<br/>Interactive Filters"]
    J["Plotly<br/>Charts and Maps"]
    K["HuggingFace Spaces<br/>Docker Deployment"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
```

### Penjelasan Alur

1. Dataset WorldPop menjadi sumber utama data populasi.
2. Rasterio membaca metadata dan nilai raster menggunakan pemrosesan berbasis window.
3. Data dibersihkan dari nilai NoData dan nilai tidak valid.
4. Data diagregasi berdasarkan wilayah administratif yang digunakan.
5. Hasil preprocessing disimpan dalam format Parquet.
6. DuckDB menjalankan kueri agregasi dan analisis.
7. Polars melakukan transformasi serta perhitungan metrik.
8. Streamlit caching mengurangi pengulangan proses kueri.
9. Streamlit menampilkan dashboard dengan filter interaktif.
10. Plotly menyajikan grafik dan peta.
11. Aplikasi dideploy melalui HuggingFace Spaces menggunakan Docker.

---

## 4. Rencana Pemrosesan Data dan Strategi Caching

### 4.1 Peran DuckDB

DuckDB digunakan sebagai mesin analitik SQL untuk memproses data hasil preprocessing.

Operasi yang direncanakan:

- Membaca file Parquet.
- Menghitung total estimasi populasi per wilayah.
- Membandingkan populasi berdasarkan tahun.
- Menghitung perubahan absolut dan persentase populasi.
- Menentukan ranking wilayah.
- Melakukan agregasi berdasarkan tahun dan wilayah.

Contoh kueri SQL:

```sql
SELECT
    region,
    year,
    SUM(population) AS total_population
FROM read_parquet('data/processed/*.parquet')
GROUP BY region, year
ORDER BY year, total_population DESC;
```

Nama kolom dan tabel akan disesuaikan dengan skema final hasil preprocessing.

### 4.2 Peran Polars

Polars digunakan untuk transformasi data yang efisien.

Operasi yang direncanakan:

- Menghitung perubahan populasi antarperiode.
- Menghitung persentase pertumbuhan.
- Membuat ranking wilayah.
- Melakukan pivot berdasarkan tahun.
- Menangani nilai kosong dan validasi hasil agregasi.

Contoh transformasi:

```python
import polars as pl

df = df.with_columns(
    (
        pl.col("population_2020")
        - pl.col("population_2010")
    ).alias("population_change")
)
```

### 4.3 Strategi Optimasi Memori dan Caching

Strategi yang digunakan:

1. Menggunakan Rasterio windowed processing untuk membaca raster per bagian.
2. Menghindari pemuatan seluruh raster ke RAM.
3. Menyimpan hasil preprocessing dalam Parquet.
4. Menggunakan DuckDB untuk agregasi langsung dari file Parquet.
5. Menggunakan Polars LazyFrame jika sesuai dengan kebutuhan transformasi.
6. Menggunakan `@st.cache_data` untuk menyimpan hasil kueri yang dapat digunakan kembali.
7. Membatasi jumlah data yang dikirim ke komponen visualisasi.
8. Menghindari penyimpanan dataset mentah pada Streamlit session state.

---

## 5. Rencana Tampilan Dashboard (Wireframe dan Fitur UI)

Dashboard NUSA DATA dirancang dengan tampilan modern, informatif, dan mudah digunakan.

### 5.1 Header dan KPI Metrics

Empat indikator utama:

1. Total Estimasi Populasi.
2. Jumlah Wilayah yang Dianalisis.
3. Wilayah dengan Populasi Tertinggi.
4. Persentase Perubahan Populasi.

### 5.2 Sidebar Filter

Fitur filter meliputi:

- Pemilihan tahun pengamatan.
- Pemilihan provinsi atau wilayah.
- Pemilihan rentang populasi.
- Pemilihan jenis analisis.

### 5.3 Tab 1 — Population Overview

Menampilkan:

- Ringkasan populasi.
- Perbandingan populasi antarperiode.
- Ranking wilayah.
- Grafik distribusi populasi.

### 5.4 Tab 2 — Temporal Analysis

Menampilkan:

- Perbandingan estimasi populasi 2010, 2015, dan 2020.
- Grafik perubahan populasi.
- Persentase pertumbuhan.
- Analisis tren antarperiode.

### 5.5 Tab 3 — Spatial Analysis

Menampilkan:

- Peta distribusi populasi.
- Peta kepadatan penduduk.
- Perbandingan distribusi antarperiode.
- Informasi wilayah berdasarkan hasil agregasi spasial.

### 5.6 Tab 4 — Data Explorer

Menampilkan:

- Tabel hasil pengolahan.
- Filter data.
- Pencarian wilayah.
- Download hasil analisis CSV.

---

## 6. Pembagian Tugas dan Tanggung Jawab

| Anggota | Tanggung Jawab |
|---|---|
| Syifa Satrio Adji | Lead Architect, integrasi pipeline, dokumentasi dan Docker |
| Anggota 2 | Data preprocessing, DuckDB dan Polars |
| Anggota 3 | Streamlit, Plotly dan deployment |

Pembagian tugas akan disesuaikan dengan jumlah anggota kelompok yang sebenarnya.

---

## 7. Teknologi yang Digunakan

| Teknologi | Fungsi |
|---|---|
| Python | Bahasa pemrograman utama |
| Rasterio | Pembacaan dan pengolahan raster |
| GeoPandas | Pengolahan data geografis |
| DuckDB | Analisis data menggunakan SQL |
| Polars | Transformasi data |
| PyArrow | Penyimpanan Parquet |
| Streamlit | Dashboard interaktif |
| Plotly | Visualisasi grafik dan peta |
| Docker | Containerization |
| HuggingFace Spaces | Deployment aplikasi |

---

## 8. Target Pengembangan

| Fase | Target |
|---|---|
| Phase 1 | Proposal, identitas dan arsitektur |
| Phase 2 | Pipeline data, DuckDB dan Polars |
| Phase 3 | Dashboard Streamlit dan visualisasi |
| Final Release | Deployment, dokumentasi dan video demo |

---

## 9. Kesimpulan Proposal

NUSA DATA merupakan produk data analitik yang dikembangkan untuk membantu eksplorasi distribusi dan perubahan populasi Indonesia menggunakan dataset WorldPop.

Dengan memanfaatkan Rasterio, DuckDB, Polars, Streamlit, dan Plotly, proyek ini mengintegrasikan proses pengolahan Big Data dengan visualisasi interaktif.

Produk ini diharapkan mampu memberikan informasi populasi yang lebih mudah dipahami, mendukung eksplorasi data spasial, serta menjadi contoh penerapan teknologi Big Data dalam analisis kependudukan.
