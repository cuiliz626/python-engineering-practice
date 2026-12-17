def parse_valid_scores(raw_scores:dict[str, str]) -> dict[str, int]:
	"""将字符串成绩转为合法整数，并筛选及格名单"""
	valid_scores: dict[str, int]={}
	for student, score_str in raw_scores.items():
		try:
			score=int(score_str)
			if not(0<=score<=100):
				raise ValueError(f"分数{score}超出0-100范围")
		except ValueError as e:
			print(f"[WARNING]跳过{student}的异常数据('{score_str}'):{e}")
		else:
			valid_scores[student]=score
	return {name: s for name, s in valid_scores.items() if s>=60}

if __name__ == "__main__":
	data={"Alice":"92", "Bob":"58", "Charlie":"abc", "David":"105", "Eve":85}
	print("\n最终及格名单:", parse_valid_scores(data))
