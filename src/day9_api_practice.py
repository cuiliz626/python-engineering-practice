import json
import time
from pathlib import Path
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_FILE = PROJECT_ROOT /"data"/"uk_api_sample.json"

def create_retrying_session(retries:int=3, backoff_factor:float=0.5)-> requests.Session:
    session = requests.Session()
    retry_strategy = Retry(
        total=retries,
        backoff_factor = backoff_factor,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session

def fetch_uk_police_data(lat:float, lng:float, date:str)-> list[dict]:
    """
    调用英国警方公开API获取指定经纬度与月份的公开时间记录(无需API key)
    """
    url = "https://data.police.uk" + "/api/crimes-street/all-crimes"
    params = {
        "lat": lat,
        "lng": lng,
        "date": date,
    }

    session = create_retrying_session()
    try:
        response = session.get(url, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as e:
        print(f"[HTTP status code error]:{e.response.status_code}->{e}")
    except requests.exceptions.Timeout:
        print(f"[Network time out] the request timed out over 10s")
    except requests.exceptions.RequestException as e:
        print(f"[Request exception] network cannot be connected:{e}")
    return []


if __name__ == '__main__':
    LIVERPOOL_LAT = 53.4084
    LIVERPOOL_LNG = -2.9916
    QUERY_DATE = '2025-01'

    print(f"The requesting for UK public data API (Coordinate {LIVERPOOL_LAT}, {LIVERPOOL_LNG}, month {QUERY_DATE})...")
    records = fetch_uk_police_data(LIVERPOOL_LAT, LIVERPOOL_LNG, QUERY_DATE)
    if records:
        print(f"GET successfully {len(records)} records! And preview the 2 pieces records:")
        print(json.dumps(records[:2], ensure_ascii=False, indent=2))
        with open(OUTPUT_FILE, mode="w", encoding="utf-8") as f:
            json.dump(records[:20], f, ensure_ascii=False, indent=2)
        print(f"The sample date has been saved to: {OUTPUT_FILE}")
    else:
        print("Cannot get the data, please check the parameters and network!")

