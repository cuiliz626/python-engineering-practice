import csv
import json
from pathlib import Path
from cleaner import clean_and_filter_record

#自动定位项目根目录
PROJECT_ROOT = Path(__file__).resolve().parent.parent
INPUT_CSV = PROJECT_ROOT/ "data" / "raw_sources.csv"
OUTPUT_JSONL = PROJECT_ROOT/ "data" / "clean_scores.jsonl"

def read_csv_data(file_path: Path) -> list[dict[str,str]]:
    """读取 CSV 文件为字典列表"""
    with open(file_path, mode='r', encoding='utf-8') as f:
        return list(csv.DictReader(f))

def save_as_jsonl(records: list[dict[str, int | str]], file_path: Path) -> None:
    with open(file_path, mode='w', encoding='utf-8') as f:
        f.write(json.dumps(records, ensure_ascii=False) + '\n')

def generate_summary(records: list[dict[str, int | str]]) -> dict[str, int | float | list[str]]:
    """根据清洗后的及格记录，生成统计汇总字典"""
    if not records:
        return {'total_passed': 0, 'average_score': 0.0, "highest_score": 0, "students": []}

    scores = [int(r["score"]) for i in records]
    names = [str(r["name"] for i in records)]

    return {
        "total_passed": len(records),
        "average_score": sum(scores) / len(records),
        "highest_score": max(records),
        "students": names,
    }

if __name__ == "__main__":
    raw_date = read_csv_data(INPUT_CSV)
    print(f"成功读取{len(raw_date)}\n")

    # 调用独立模块清洗数据
    valid_data = clean_and_filter_record(raw_date, min_score=60)

    # 导出为JSONL
    save_as_jsonl(valid_data, OUTPUT_JSONL)
    print(f"\n清洗完成！共保留{len(valid_data)}条及格记录，已保存至{OUTPUT_JSONL}")

    # 生成统计报告
    summary = generate_summary(valid_data)
    save_as_jsonl(summary, OUTPUT_JSONL)

    print(f"全部处理完成，汇总报告如下: \n{json.dumps(summary, ensure_ascii=False, indent=2)}")
