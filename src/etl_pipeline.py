from pathlib import Path
import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)

def creating_retrying_session(retries: int=3, backoff_factor: float=0.5) -> requests.Session:
    """
    Create auto-retry HTTP session
    """
    session = requests.session()
    retry_strategy = Retry(
        total=retries,
        backoff_factor=backoff_factor,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("http://", adapter)
    session.mount("http://", adapter)
    return session

def extract(lat:float, lng:float, date: str) -> list:
    """Extract public API from UK police according to the coordinates and month"""
    url = "https://data.police.uk" + "/api/crimes-street/all-crime"
    params = {"lat": lat, "lng":lng, "date": date}
    headers = {"User_Agent": "PythonETLPipeline/1.0"}

    print(f"Exctracting data from {lat}, {lng}, | Month: {date}...")
    session = creating_retrying_session()
    response = session.get(url, params=params, headers=headers, timeout=15)
    response.raise_for_status()

    records = response.json()
    print(f"Successfully extract {len(records)} pieces of json data")
    return records

def transform(raw_records: list[dict]) -> pd.DataFrame:
    """Tranform flatten, cleans data and standalize"""
    print(f"Flattening JSON data...")
    if not raw_records:
        return pd.DataFrame()

    df = pd.json_normalize(raw_records, sep="_")
    column_mapping = {
        "id": "crime_id",
        "month": "report_month",
        "ccategory": "crime_category",
        "location_street_name": "street_name",
        "location_longitude": "longitude",
        "outcome_status_category": "outcome_status",
    }
    available_cols = [col for col in column_mapping if col in df.columns]
    clean_df = df[available_cols].rename(columns=column_mapping).copy()

     # standarlized data
    if "latitude" in clean_df.columns:
        clean_df["latitude"] = pd.to_numeric(clean_df["latitude"], errors="coerce")
    if "longitude" in clean_df.columns:
        clean_df["longitude"] = pd.to_numeric(clean_df["longitude"], errors="coerce")
    if "outcome_status" in clean_df.columns:
        clean_df["outcome_status"] = clean_df["outcome_status"].fillna("Under Investigation")

    # remove duplicate
    clean_df = clean_df.drop_duplicates(subset=["crime_id"])
    print(f"Data has been cleaned! The 2-dim table is below: {clean_df.shape[0]} rows * {clean_df.shape[1]} columns")
    return clean_df

def load(df: pd.DataFrame, output_path: Path) -> None:
    """The cleaned data will be compressed with snappy and saved as Parquet file"""
    print(f"Writing into file: {output_path.name}...")
    if df.empty:
        print("data is empty, skip writing")
        return

    df.to_parquet(output_path, engine="pyarrow", compression="snappy", index=False)
    size_kb = output_path.stat().st_size / 1024
    print(f"Write completed! The final size of the file is {size_kb:.2f} KB")

def run_etl_pipeline(lat: float, lng: float, date: str) -> None:
    """The chaining end-to-end ELT pipeline"""
    output_file = DATA_DIR / f"Liverpool_crime_{date}.parquet"
    try:
        raw_df = extract(lat=lat, lng=lng, date=date)
        clean_df = transform(raw_df)
        load(clean_df, output_file)
        print("\n End-to-End ETL pipeline completed! Review first 3 data")
        print(clean_df.head(3).to_string(index=False))
    except requests.exceptions.RequestException as e:
        print(f"ETL fail: network request error: {e}")
    except Exception as e:
        print(f"\n ETL fail: network request error: {e}")

if __name__ == "__main__":
    run_etl_pipeline(lat=53.4084, lng=-2.9916, date="2025-01")