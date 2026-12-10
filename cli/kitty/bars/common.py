#!/usr/bin/env python3
"""Funções comuns das barras do kitty (janelas docadas que desenham uma linha)."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import time

# Tokyo Night
FG = (192, 202, 245)
BLUE = (122, 162, 247)
GREEN = (158, 206, 106)
CYAN = (125, 207, 255)
YELLOW = (224, 175, 104)
RED = (247, 118, 142)
DIM = (86, 95, 137)

ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")


def color(text: str, fg: tuple[int, int, int], bold: bool = False) -> str:
	prefix = "\x1b[1m" if bold else ""
	return f"{prefix}\x1b[38;2;{fg[0]};{fg[1]};{fg[2]}m{text}\x1b[22;39m"


def run(command: list[str], timeout: float = 3.0) -> str | None:
	try:
		result = subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=False)
	except (OSError, subprocess.TimeoutExpired):
		return None
	if result.returncode != 0:
		return None
	return result.stdout.strip()


def kitty_state() -> list[dict]:
	"""Estado do kitty via remote control (precisa do listen_on do kitty.conf)."""
	output = run(["kitten", "@", "ls"])
	if not output:
		return []
	try:
		return json.loads(output)
	except json.JSONDecodeError:
		return []


def focused_tab_and_window(state: list[dict] | None = None) -> tuple[dict | None, dict | None]:
	"""Aba ativa e janela focada da janela do SO focada, ignorando as próprias barras."""
	state = kitty_state() if state is None else state
	os_window = next((w for w in state if w.get("is_focused")), state[0] if state else None)
	if not os_window:
		return None, None
	tab = next((t for t in os_window.get("tabs", []) if t.get("is_active")), None)
	if not tab:
		return None, None
	windows = [w for w in tab.get("windows", []) if "bars/" not in " ".join(w.get("cmdline", []))]
	window = next((w for w in windows if w.get("is_focused")), windows[0] if windows else None)
	return tab, window


# Estados do protocolo OSC 7501, do mais urgente ao menos: (rótulo, cor).
AGENT_STATES = {
	"blocked": ("esperando você", "YELLOW"),
	"error": ("falhou", "RED"),
	"working": ("trabalhando", "BLUE"),
	"done": ("terminou", "GREEN"),
	"idle": ("ocioso", "DIM"),
}


def agent_statuses(state: list[dict]) -> list[str]:
	"""Um texto por programa que reporta status (OSC 7501), com o estado mais urgente dele."""
	urgency = list(AGENT_STATES)
	best: dict[str, str] = {}
	for os_window in state:
		for tab in os_window.get("tabs", []):
			for window in tab.get("windows", []):
				for report in window.get("program_status") or []:
					app = report.get("app") or "agente"
					status = report.get("state")
					if status not in AGENT_STATES:
						continue
					if app not in best or urgency.index(status) < urgency.index(best[app]):
						best[app] = status
	colors = {"YELLOW": YELLOW, "RED": RED, "BLUE": BLUE, "GREEN": GREEN, "DIM": DIM}
	items = []
	for app, status in sorted(best.items(), key=lambda item: urgency.index(item[1])):
		label, name = AGENT_STATES[status]
		items.append(color(f"{app}: {label}", colors[name], bold=status == "blocked"))
	return items


def draw(left: list[str], right: list[str]) -> None:
	"""Desenha uma linha com `left` colado à esquerda e `right` à direita."""
	columns = shutil.get_terminal_size((100, 1)).columns
	left, right = list(left), list(right)

	def width(items: list[str]) -> int:
		return len(ANSI_RE.sub("", "  ".join(items)))

	# Janela estreita: tira itens da direita e depois da esquerda, em vez de quebrar a linha.
	while width(left) + width(right) + 4 > columns and (right or len(left) > 1):
		(right or left).pop()
	left_text = "  ".join(left)
	right_text = "  ".join(right)
	used = width(left) + width(right) + 2
	gap = max(columns - used, 1)
	line = f" {left_text}{' ' * gap}{right_text} "
	background = "\x1b[49m"  # fundo padrão do terminal, para a barra não destoar
	sys.stdout.write(f"\r{background}\x1b[2K{line}\x1b[0m")
	sys.stdout.flush()


def loop(render, interval: float = 5.0) -> None:
	sys.stdout.write("\x1b[?25l\x1b[?7l")  # esconde o cursor e desliga a quebra automática de linha
	try:
		while True:
			render()
			time.sleep(interval)
	except KeyboardInterrupt:
		sys.stdout.write("\x1b[?25h\x1b[?7h")

