from pathlib import Path
import math
import time

import numpy as np
import rasterio
import pyarrow as pa
import pyarrow.parquet as pq
from rasterio.windows import Window


# Lokasi dataset asli dari Tugas 1
SOURCE_DIR = (
    Path.home()
    / "Desktop/tugas1-abd-2026/data/raw"
)

# Lokasi hasil pengolahan Tugas 2
OUTPUT_FILE = Path("data/processed/population_grid.parquet")

# Resolusi grid geografis
CELL_SIZE = 0.25

# Jumlah baris raster yang dibaca setiap proses
CHUNK_ROWS = 32


def process_raster(file_path):
    """Membaca raster bertahap dan mengagregasikan populasi."""

    year = int(file_path.name.split("_")[3])

    print(f"\nMemproses tahun {year}...")
    start = time.time()

    with rasterio.open(file_path) as src:
        height = src.height
        width = src.width

        pixel_width = abs(src.transform.a)
        pixel_height = abs(src.transform.e)

        n_cols = math.ceil(width * pixel_width / CELL_SIZE)
        n_rows = math.ceil(height * pixel_height / CELL_SIZE)
        n_bins = n_rows * n_cols

        population_sum = np.zeros(n_bins, dtype=np.float64)
        pixel_count = np.zeros(n_bins, dtype=np.int64)

        # Indeks kolom geografis dihitung sekali
        col_indices = np.arange(width)
        col_bins = np.floor(
            col_indices * pixel_width / CELL_SIZE
        ).astype(np.int32)

        total_chunks = math.ceil(height / CHUNK_ROWS)

        for chunk_number, row_start in enumerate(
            range(0, height, CHUNK_ROWS), start=1
        ):
            rows = min(CHUNK_ROWS, height - row_start)

            window = Window(0, row_start, width, rows)

            masked_data = src.read(
                1,
                window=window,
                masked=True
            )

            values = np.asarray(masked_data.data)

            valid = (
                ~np.ma.getmaskarray(masked_data)
                & np.isfinite(values)
                & (values >= 0)
            )

            row_indices = np.arange(
                row_start,
                row_start + rows
            )

            row_bins = np.floor(
                row_indices * pixel_height / CELL_SIZE
            ).astype(np.int32)

            bin_ids = (
                row_bins[:, None] * n_cols
                + col_bins[None, :]
            )

            valid_ids = bin_ids[valid]
            valid_values = values[valid]

            population_sum += np.bincount(
                valid_ids,
                weights=valid_values,
                minlength=n_bins
            )

            pixel_count += np.bincount(
                valid_ids,
                minlength=n_bins
            )

            if chunk_number % 20 == 0 or chunk_number == total_chunks:
                print(
                    f"  Progres: {chunk_number}/{total_chunks} bagian"
                )

        # Simpan hanya grid yang memiliki data valid
        occupied = np.flatnonzero(pixel_count > 0)

        grid_rows = occupied // n_cols
        grid_cols = occupied % n_cols

        left = src.bounds.left
        right = src.bounds.right
        top = src.bounds.top
        bottom = src.bounds.bottom

        longitude = left + (grid_cols + 0.5) * CELL_SIZE
        latitude = top - (grid_rows + 0.5) * CELL_SIZE

        # Pastikan koordinat tetap berada dalam batas raster
        longitude = np.clip(longitude, left, right)
        latitude = np.clip(latitude, bottom, top)

        sums = population_sum[occupied]
        counts = pixel_count[occupied]

        table = pa.table({
            "year": np.full(len(occupied), year, dtype=np.int16),
            "grid_row": grid_rows.astype(np.int32),
            "grid_col": grid_cols.astype(np.int32),
            "longitude": longitude.astype(np.float64),
            "latitude": latitude.astype(np.float64),
            "population_sum": sums,
            "pixel_count": counts,
            "population_mean": sums / counts,
        })

        print("  Jumlah grid berisi data:", len(occupied))
        print("  Total estimasi populasi:", round(float(sums.sum()), 2))
        print("  Waktu proses:", round(time.time() - start, 2), "detik")

        return table


def main():
    files = sorted(
        SOURCE_DIR.glob("IDN_ppp_v2b_*_UNadj.tif")
    )

    if len(files) != 3:
        raise FileNotFoundError(
            f"Seharusnya ada 3 raster, ditemukan {len(files)}."
        )

    tables = []

    for file_path in files:
        tables.append(process_raster(file_path))

    combined = pa.concat_tables(tables)

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    pq.write_table(
        combined,
        OUTPUT_FILE,
        compression="zstd"
    )

    print("\n" + "=" * 50)
    print("PIPELINE SELESAI")
    print("Jumlah baris:", combined.num_rows)
    print("Kolom:", combined.column_names)
    print("File:", OUTPUT_FILE)
    print(
        "Ukuran file:",
        round(OUTPUT_FILE.stat().st_size / (1024 * 1024), 2),
        "MB"
    )


if __name__ == "__main__":
    main()
