import time
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
INPUT_CSV = PROJECT_ROOT / "data" / "flattened_uk_crime.csv"
BENCH_DIR = PROJECT_ROOT / "benchmark_temp"
BENCH_DIR.mkdir(exist_ok=True)

def run_benchmark(multiplier: int=2500) -> None:
    # read oringial 20 rows data, and extend to 50,000
    base_df = pd.read_csv(INPUT_CSV)
    big_df = pd.concat([base_df]*multiplier, ignore_index=True)
    print(f"The data has been generated: {len(big_df)} rows * {big_df.columns} columns")

    formats = {
        "CSV without compressed": (BENCH_DIR / "big_data.csv", "CSV", None),
        "Parquet (Snappy)": (BENCH_DIR / "big_snappy.parquet", "parquet", "snappy"),
        "Parque (Gzip)": (BENCH_DIR / "big_gzip.parquet", "parquet", "gzip")
    }

    for label, (file_path, fmt, comp) in formats.items():
        t0 = time.perf_counter()
        if fmt=="csv":
            big_df.to_csv(file_path, index=False)
        else:
            big_df.to_parquet(file_path, engine="pyarrow", compression=comp, index=False)
        write_time = (time.perf_counter() - t0) * 1000

        t1 = time.perf_counter()
        if fmt=="csv":
            _ = pd.read_csv(file_path)
        else:
            _ = pd.read_parquet(file_path)
        read_time = (time.perf_counter() - t1) * 1000

        size_kb = file_path.stat().st_size / 1024
        print(f"{label}")
        print(f" - The size of the file: {size_kb:8.2f}KB")
        print(f" - The time for writing: {write_time:8.2f}ms | The time for read: {read_time:8.2f}ms\n")

if __name__ == "__main__":
    run_benchmark(multiplier=2500)


