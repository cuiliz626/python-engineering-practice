import json
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
INPUT_JSON = PROJECT_ROOT / "data" / "uk_api_sample.json"
OUTPUT_CSV = PROJECT_ROOT / "data" / "flattened_uk_crime.csv"

def parse_with_native_python(raw_records: list[dict]) -> list[dict]:
    """
    Manually extract and flatten core fields using native Python dictionary operations
    """
    flat_rows = []
    for item in raw_records:
        location = item.get("location") or {}
        street = location.get("street") or {}
        outcome = item.get("outcome_status") or {}

        flat_rows.append({
            "crime_id": item.get("id"),
            "month": item.get("month"),
            "category": item.get("category"),
            "street_name": street.get("name"),
            "latitude": location.get("latitude"),
            "longitude": location.get("longitude"),
            "outcome": outcome.get("category", "调查中/暂无结果")
        })
    return flat_rows

def parse_with_pandas(raw_records: list[dict]) -> pd.DataFrame:
    """
    Method2: using pandas.json.normalize()
    """
    df = pd.json_normalize(raw_records, sep="_")    # location.street.name->location_street_name
    return df

if __name__ == "__main__":
    # read Json file
    with open(INPUT_JSON) as f:
        data = json.load(f)

    # python-parse
    native_python = parse_with_native_python(data)
    print("The 1st method to flatten the first two outcomes")
    print(json.dumps(native_python[:2], ensure_ascii=False, indent=2))

    # Pandas flatten
    df_result = parse_with_pandas(data)
    print(f"The 2nd method to flatten 2-dim table:{df_result.shape[0]} 行 * {df_result.shape[1]} 列" )
    print("Flatten all columns", list(df_result.columns))

    # Export 2-dim table as CSV
    df_result.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")
    print(f"\n Normalized table has been saved to {OUTPUT_CSV}")