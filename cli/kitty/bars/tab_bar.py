"""Texto das abas da barra lateral do kitty: programa rodando ou pasta atual.

O título da janela é atualizado pelo shell na hora em que um comando começa e termina,
e o kitty redesenha a barra nesse momento. Já `tab.active_exe` só era relido minutos
depois, por isso o nome demorava a mudar.
"""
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
	# No prompt o título é "usuario@host: /caminho" (ou só o caminho): mostra a pasta.
	if ": " in title:
		return _folder(title.rsplit(": ", 1)[-1])
	# O kitty abrevia caminhos longos com "…" no início (ex.: "…/workspaces/x/y").
	program = title.split()[0]
	if title[0] in "~…" or (title[0] == "/" and program == title):
		return _folder(title)
	# Com um comando rodando o título é o comando: mostra só o programa (primeira palavra).
	return _folder(program) if program[0] == "/" else program
