
# Dataset Documentation — NUSA DATA

## 1. Informasi Dataset

- **Nama Dataset:** Indonesia 100m Population (WorldPop)
- **Produk:** NUSA DATA — Indonesia Population Analytics Dashboard
- **Sumber:** WorldPop, University of Southampton
- **URL:** https://hub.worldpop.org/doi/10.5258/SOTON/WP00114
- **Periode:** 2010, 2015, 2020
- **Format:** GeoTIFF (.tif)
- **Ukuran:** Sekitar 881 MB per file, total sekitar 2,64 GB.
- **Dimensi Raster:** 55.234 kolom × 20.287 baris.
- **Jumlah Sel:** 1.120.532.158 sel per raster.
- **Resolusi:** Sekitar 100 meter.
- **Tipe Data:** Float32.
- **Metrik:** Estimasi jumlah penduduk per sel raster.

## 2. Daftar File

| Tahun | Nama File |
|---|---|
| 2010 | IDN_ppp_v2b_2010_UNadj.tif |
| 2015 | IDN_ppp_v2b_2015_UNadj.tif |
| 2020 | IDN_ppp_v2b_2020_UNadj.tif |

## 3. Struktur Folder

```text
data/
├── raw/
│   ├── IDN_ppp_v2b_2010_UNadj.tif
│   ├── IDN_ppp_v2b_2015_UNadj.tif
│   └── IDN_ppp_v2b_2020_UNadj.tif
├── processed/
└── README.md
```

## 4. Skema Data Hasil Pengolahan

Data asli merupakan raster GeoTIFF. Berikut rancangan kolom untuk data hasil preprocessing:

| Kolom | Tipe | Deskripsi |
|---|---|---|
| longitude | Float64 | Koordinat bujur |
| latitude | Float64 | Koordinat lintang |
| population | Float32 | Estimasi populasi |
| year | Int16 | Tahun pengamatan |
| region | Utf8 | Wilayah administratif hasil agregasi |

Kolom `region` memerlukan proses penggabungan spasial dengan data batas administrasi.

## 5. Proses Pengolahan

1. Membaca raster menggunakan Rasterio.
2. Memeriksa metadata, koordinat, resolusi, dan nilai NoData.
3. Membersihkan nilai yang tidak valid.
4. Memproses raster secara bertahap menggunakan windowed processing.
5. Melakukan agregasi berdasarkan wilayah administratif.
6. Menyimpan data hasil pengolahan ke format Parquet.
7. Menggunakan DuckDB untuk kueri analitik.
8. Menggunakan Polars untuk transformasi data.
9. Menyediakan hasil analisis untuk dashboard Streamlit.

## 6. Penyimpanan Data

- Data mentah disimpan di `data/raw/`.
- Data hasil pengolahan disimpan di `data/processed/`.
- File mentah dan hasil pengolahan tidak diunggah ke GitHub.
- Folder data dilindungi melalui `.gitignore`.

## 7. Atribusi dan Referensi

Dataset bersumber dari WorldPop, University of Southampton.

Referensi resmi:
https://hub.worldpop.org/doi/10.5258/SOTON/WP00114

Penggunaan data mengikuti ketentuan lisensi dan atribusi pada sumber resmi.
