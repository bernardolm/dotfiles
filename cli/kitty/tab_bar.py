from __future__ import annotations


def _folder(path: str) -> str:
	path = path.strip()
	if path in ("~", "/"):
		return path
	return path.rstrip("/").rsplit("/", 1)[-1] or path


def draw_title(data: dict) -> str:
	title = (data.get("title") or "").strip()
	if not title:
		return "-"
	if ": " in title:
		return _folder(title.rsplit(": ", 1)[-1])
	program = title.split()[0]
	if title[0] in "~…" or (title[0] == "/" and program == title):
		return _folder(title)
	return _folder(program) if program[0] == "/" else program
