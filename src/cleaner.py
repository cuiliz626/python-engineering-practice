def clean_and_filter_record(
        raw_rows:list[dict[str,str]], min_score:int = 60
)->list[dict[str, int|str]]:
    """
    清洗csv，读取原始字符串记录，过滤异常值和不及格成绩
    返回格式如[{"name":"Alice", "score":60}]
    """
    cleaned_records: list[dict[str,int|str]] = []

    for row in raw_rows:
        name = row.get("name", "").strip()
        score_str = row.get("score", "").strip()

        try:
            score = int(score_str)
            if not (0<=score<=100):
                raise ValueError(f"分数{score}超出0-100范围")
        except ValueError as e:
            print(f"数据清洗条跳过{name}:'{score_str}'->{e}")
            continue

        if score >= min_score:
            cleaned_records.append({"name": name, "score": score})

    return cleaned_records