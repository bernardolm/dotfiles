#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import re
import shutil
import signal
import subprocess
from pathlib import Path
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


def run(command: list[str], timeout: float = 3.0, env: dict | None = None, strip: bool = True) -> str | None:
	try:
		result = subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=False, env=env)
	except (OSError, subprocess.TimeoutExpired):
		return None
	if result.returncode != 0:
		return None
	return result.stdout.strip() if strip else result.stdout


def kitty_state() -> list[dict]:
	output = run(["kitten", "@", "ls"])
	if not output:
		return []
	try:
		return json.loads(output)
	except json.JSONDecodeError:
		return []


def focused_tab_and_window(state: list[dict] | None = None) -> tuple[dict | None, dict | None]:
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


def tab_separator() -> str:
	try:
		text = (Path(__file__).resolve().parent.parent / "tab.conf").read_text()
	except OSError:
		return " • "
	match = re.search(r"^tab_separator\s+['\"]?(.*?)['\"]?\s*$", text, re.MULTILINE)
	return match.group(1) if match else " • "


def draw(left: list[str], right: list[str], sep: str = " ") -> None:
	columns = shutil.get_terminal_size((100, 1)).columns
	left, right = list(left), list(right)

	def width(items: list[str]) -> int:
		return len(ANSI_RE.sub("", sep.join(items)))

	while width(left) + width(right) + 4 > columns and (right or len(left) > 1):
		(right or left).pop()
	left_text = sep.join(left)
	right_text = sep.join(right)
	used = width(left) + width(right) + 2
	gap = max(columns - used, 1)
	line = f" {left_text}{' ' * gap}{right_text} "
	rows = shutil.get_terminal_size((100, 3)).lines
	middle = rows // 2 + 1
	screen = "\x1b[49m"
	for row in range(1, rows + 1):
		screen += f"\x1b[{row};1H\x1b[2K" + (line if row == middle else "")
	sys.stdout.write(screen + "\x1b[0m")
	sys.stdout.flush()


def loop(render, interval: float = 5.0) -> None:
	signal.signal(signal.SIGHUP, lambda *_: os.execv(sys.executable, [sys.executable, *sys.argv]))
	sys.stdout.write("\x1b[?25l\x1b[?7l")  # esconde o cursor e desliga a quebra automática de linha
	try:
		while True:
			try:
				render()
			except Exception as error:
				draw([color(f"erro na barra: {error!r}", RED)], [])
			time.sleep(interval)
	except KeyboardInterrupt:
		sys.stdout.write("\x1b[?25h\x1b[?7h")

