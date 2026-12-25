import time
import requests

def fetch_paginated_works(query: str, max_page: int = 3, per_page: int = 5) -> list[dict]:
    """API 分页参数处理，使用while循环拉取"""
    base_url = "https://api." + "openalex.org/works"
    # header_url = {
    #     "User-Agent": "PythonEngineeringPractice/1.0 (mailto:cuiliz626@outlook.com)"
    # }
    all_results = []
    current_page = 1

    while current_page <= max_page:
        params = {
            "search": query,
            "page": current_page,
            "per_page": per_page,
        }
        print(f"正在拉取{current_page}页数据...")
        resp = requests.get(base_url, params=params, timeout=10)
        resp.raise_for_status()

        items = resp.json().get("results", [])
        if not items:
            break

        all_results.extend(items)
        current_page += 1
        time.sleep(0.3)
    return all_results

if __name__ == "__main__":
    papers = fetch_paginated_works(query="liverpool data engineering", max_page=3, per_page=5)
    print(f"\n翻页抓取完成！共收集{len(papers)}条记录，第一条标题{papers[0].get('title')}")