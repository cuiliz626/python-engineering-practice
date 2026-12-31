from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
INPUT_CSV = PROJECT_ROOT / "data" / "flattened_uk_crime.csv"
OUTPUT_PARQUET = PROJECT_ROOT / "data" / "uk_crimes_compressed.parquet"

def convert_csv_to_parquet(csv_path: Path, parquet_path: Path) -> None:
    """
    Read a csv file, standardize the data types, and save it as a Snappy-compredded Parquet file
    """
    df = pd.read_csv(csv_path)

    if "location_latitude" in df.columns:
        df["location_latitude"] = pd.to_numeric(df["location_latitude"], errors="coerce")
    if "location_longitude" in df.columns:
        df["location_longitude"] = pd.to_numeric(df["location_longitude"], errors='coerce')

    df.to_parquet(parquet_path, engine="pyarrow", compression="snappy", index=False)
    print(f"Successfully saved as Parquet file: {parquet_path}")

def verify_and_compare(csv_path: Path, parquet_path: Path) -> None:
    """
    Compare the size of csv and parquet file, and verify the column type and column-pruning query
    """
    csv_size = csv_path.stat().st_size
    parquet_size = parquet_path.stat().st_size

    print(f"The size of two file comparison")
    print(f"The original size is {csv_size:,} Bytes")
    print(f"The parquet size(Snappy-compressed): {parquet_size:,} Bytes")

    # Demonstate the pros of parquet, read 2 columns
    target_cols = ["category", "location_street_name"]
    df_subset = pd.read_parquet(parquet_path, columns=target_cols)

    print(f"Column-Pruned Reading and Data Type")
    print(f"The column type: {df_subset.dtypes}")
    print(f"First 3 column review: {df_subset.head(3)}")

if __name__ == "__main__":
    convert_csv_to_parquet(INPUT_CSV, OUTPUT_PARQUET)
    verify_and_compare(INPUT_CSV, OUTPUT_PARQUET)



