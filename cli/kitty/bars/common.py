#!/usr/bin/env /opt/homebrew/bin/python3
from __future__ import annotations

import glob
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import threading
import time
from collections.abc import Callable, Iterable
from functools import cached_property
from pathlib import Path
from typing import TypeAlias

PYTHON = "/opt/homebrew/bin/python3"
BARS = ("top", "bottom")
BAR_DOCK_SIZE = 1
BARS_CONFIG_DIR = Path.home() / ".config/kitty/bars"
BRANCH_SYMBOL = "\ue0a0"
ATUIN_EVERY = 60.0

# Tokyo Night
FG = (192, 202, 245)
BLUE = (122, 162, 247)
GREEN = (158, 206, 106)
CYAN = (125, 207, 255)
YELLOW = (224, 175, 104)
RED = (247, 118, 142)
DIM = (86, 95, 137)

ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")


# Terminal output and subprocess helpers
def color(text: str, fg: tuple[int, int, int], bold: bool = False) -> str:
	prefix = "\x1b[1m" if bold else ""
	return f"{prefix}\x1b[38;2;{fg[0]};{fg[1]};{fg[2]}m{text}\x1b[22;39m"


def run(command: list[str], timeout: float = 3.0, env: dict | None = None, strip: bool = True) -> str | None:
	try:
		result = subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=False, env=env)
	except OSError, subprocess.TimeoutExpired:
		return None
	if result.returncode != 0:
		return None
	return result.stdout.strip() if strip else result.stdout


_BACKGROUND: dict[str, dict] = {}


def background_value(key: str, fetch: Callable[[], str | None], every: float) -> str | None:
	slot = _BACKGROUND.get(key)
	if slot is None:
		slot = _BACKGROUND[key] = {"value": None}

		def refresh() -> None:
			while True:
				slot["value"] = fetch()
				time.sleep(every)

		threading.Thread(target=refresh, daemon=True).start()
	return slot["value"]


# Kitty remote-control helpers
def kitten_command(*args: str, target: str | None = None) -> list[str]:
	return ["kitten", "@", *(["--to", target] if target else []), *args]


def kitten(*args: str, target: str | None = None) -> str:
	command = kitten_command(*args, target=target)
	return subprocess.run(command, capture_output=True, text=True, check=True).stdout.strip()


def close_focused_window_or_keep_last() -> bool:
	target = find_socket()
	state = json.loads(kitten("ls", target=target))
	os_window = next(
		(w for w in state if w.get("is_focused")),
		next((w for w in state if w.get("last_focused")), state[0] if state else None),
	)
	if not os_window:
		return False

	tabs = os_window.get("tabs", [])
	docked_ids = {
		window_id
		for tab in tabs
		for group in tab.get("groups", [])
		if group.get("dock")
		for window_id in group.get("windows", [])
	}
	terminal_windows = [
		window
		for tab in tabs
		for window in tab.get("windows", [])
		if window.get("id") not in docked_ids and "bars/" not in " ".join(window.get("cmdline", []))
	]
	if len(terminal_windows) <= 1:
		return False

	focused = next((window for window in terminal_windows if window.get("is_focused")), None)
	if not focused:
		active_tab = next((tab for tab in tabs if tab.get("is_active")), None)
		focused = next(
			(
				window
				for window in (active_tab or {}).get("windows", [])
				if window.get("id") not in docked_ids and "bars/" not in " ".join(window.get("cmdline", []))
			),
			None,
		)
	if not focused:
		return False

	kitten("close-window", "--match", f"id:{focused['id']}", target=target)
	return True


def find_socket() -> str | None:
	if os.environ.get("KITTY_LISTEN_ON"):
		return os.environ["KITTY_LISTEN_ON"]
	for path in sorted(glob.glob("/tmp/kitty-*"), key=os.path.getmtime, reverse=True):
		target = f"unix:{path}"
		if subprocess.run(kitten_command("ls", target=target), capture_output=True, check=False).returncode == 0:
			return target
	return None


def dock_launch_args(edge: str, match: str | None = None) -> list[str]:
	return [
		"launch",
		"--type=os-window-dock",
		f"--dock-edge={edge}",
		f"--dock-size={BAR_DOCK_SIZE}",
		"--dock-skip-focus",
		f"--color={BARS_CONFIG_DIR / f'{edge}.conf'}",
		"--spacing=padding=0",
		"--spacing=margin=0",
		*([f"--match={match}"] if match else []),
		"sh",
		"-c",
		f'exec {PYTHON} "$HOME/.config/kitty/bars/{edge}.py"',
	]


# Kitty state and tab-title helpers
def kitty_state() -> list[dict]:
	output = run(kitten_command("ls"))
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


def _folder(path: str) -> str:
	path = path.strip()
	if path == "~":
		return str(Path.home())
	if path.startswith("~/"):
		path = str(Path(path).expanduser())
	if path == "/":
		return path
	return path.rstrip("/").rsplit("/", 1)[-1] or path


def _cwd(data: dict) -> str:
	if data.get("cwd"):
		return data["cwd"]
	try:
		return data["tab"].active_wd or ""
	except KeyError, AttributeError, OSError:
		return ""


def draw_title(data: dict) -> str:
	title = (data.get("title") or "").strip()
	if not title:
		return "-"
	if ": " in title:
		return _folder(title.rsplit(": ", 1)[-1])
	program = title.split()[0]
	if title[0] in "~…" or (title[0] == "/" and program == title):
		return _folder(title)
	program = _folder(program) if program[0] == "/" else program
	folder = _folder(_cwd(data)) if _cwd(data) else ""
	return f"{program} {folder}" if folder else program


def draw_tab_title(data: dict) -> str:
	cwd = _cwd(data)
	if cwd:
		path = Path(cwd).expanduser()
		return path.name or str(path)
	title = draw_title(data)
	if title == "-":
		return title
	path = Path(title).expanduser()
	return path.name or str(path) if path.is_absolute() else title


# Git status helpers
def _read(path: Path) -> str:
	try:
		return path.read_text().strip()
	except OSError:
		return ""


def git_state(git_dir: Path) -> str | None:
	for folder, label in (("rebase-merge", "REBASING"), ("rebase-apply", "REBASING")):
		if (git_dir / folder).is_dir():
			current = _read(git_dir / folder / ("msgnum" if folder == "rebase-merge" else "next"))
			total = _read(git_dir / folder / ("end" if folder == "rebase-merge" else "last"))
			return f"({label} {current}/{total})" if current and total else f"({label})"
	for name, label in (
		("MERGE_HEAD", "MERGING"),
		("CHERRY_PICK_HEAD", "CHERRY-PICKING"),
		("REVERT_HEAD", "REVERTING"),
		("BISECT_LOG", "BISECTING"),
	):
		if (git_dir / name).exists():
			return f"({label})"
	return None


def _parse_git_status(output: str) -> dict:
	info = {
		"branch": "",
		"oid": "",
		"ahead": 0,
		"behind": 0,
		"stash": 0,
		"conflicted": False,
		"deleted": False,
		"renamed": False,
		"modified": False,
		"staged": False,
		"untracked": False,
	}
	for line in output.splitlines():
		if line.startswith("# branch.head "):
			info["branch"] = line.split(" ", 2)[2]
		elif line.startswith("# branch.oid "):
			info["oid"] = line.split(" ", 2)[2]
		elif line.startswith("# branch.ab "):
			_, _, plus, minus = line.split()
			info["ahead"], info["behind"] = int(plus[1:]), int(minus[1:])
		elif line.startswith("# stash "):
			info["stash"] = int(line.split()[2])
		elif line.startswith("u "):
			info["conflicted"] = True
		elif line.startswith("? "):
			info["untracked"] = True
		elif line[:2] in ("1 ", "2 "):
			index, worktree = line[2], line[3]
			info["renamed"] |= line[0] == "2"
			info["deleted"] |= "D" in (index, worktree)
			info["modified"] |= worktree in "MT"
			info["staged"] |= index in "AMCT"
	return info


def _git_metrics(cwd: str) -> str:
	numstat = run(["git", "-C", cwd, "diff", "--numstat"], timeout=5.0) or ""
	added = removed = 0
	for line in numstat.splitlines():
		columns = line.split("\t")
		added += int(columns[0]) if columns[0].isdigit() else 0
		removed += int(columns[1]) if columns[1].isdigit() else 0
	return (f"+{added}" if added else "") + (f"-{removed}" if removed else "")


def _git_symbols(info: dict) -> str:
	flags = (
		("=", info["conflicted"]),
		(f"${info['stash']}", info["stash"]),
		("✘", info["deleted"]),
		("»", info["renamed"]),
		("!", info["modified"]),
		("+", info["staged"]),
		("?", info["untracked"]),
	)
	symbols = "".join(symbol for symbol, active in flags if active)
	ahead, behind = info["ahead"], info["behind"]
	if ahead and behind:
		symbols += f"⇕⇡{ahead}⇣{behind}"
	elif ahead:
		symbols += f"⇡{ahead}"
	elif behind:
		symbols += f"⇣{behind}"
	return symbols


def git_status(cwd: str | None, symbol: str = BRANCH_SYMBOL) -> str | None:
	if not cwd:
		return None
	info = run(["git", "-C", cwd, "rev-parse", "--is-inside-work-tree", "--absolute-git-dir"])
	if not info or not info.startswith("true"):
		return None
	git_dir = Path(info.splitlines()[1])

	output = run(["git", "-C", cwd, "status", "--porcelain=v2", "--branch", "--show-stash"], timeout=5.0)
	if output is None:
		return None
	parsed = _parse_git_status(output)

	if parsed["branch"] == "(detached)":
		parts = [f"{symbol} HEAD ({parsed['oid'][:4]})"]
	else:
		parts = [f"{symbol} {parsed['branch']}"]
	if metrics := _git_metrics(cwd):
		parts.append(metrics)
	if state := git_state(git_dir):
		parts.append(state)
	if symbols := _git_symbols(parsed):
		parts.append(f"[{symbols}]")
	return " ".join(parts)


def openvpn_on() -> bool:
	return run(["pgrep", "-x", "openvpn"]) is not None


def local_ip_address() -> str | None:
	try:
		with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
			sock.connect(("192.0.2.1", 9))
			return sock.getsockname()[0]
	except OSError:
		return None


def atuin_commands() -> str | None:
	output = run(["atuin", "stats"], timeout=30.0) or ""
	match = re.search(r"Unique commands:\s+(\d+)", output)
	return match.group(1) if match else None


class Context:
	@cached_property
	def state(self) -> list[dict]:
		return kitty_state()

	@cached_property
	def focus(self) -> tuple[dict | None, dict | None]:
		return focused_tab_and_window(self.state)

	@property
	def tab(self) -> dict | None:
		return self.focus[0]

	@property
	def window(self) -> dict | None:
		return self.focus[1]

	@property
	def cwd(self) -> str | None:
		return (self.window or {}).get("cwd")


WidgetOutput: TypeAlias = str | Iterable[str] | None
Widget: TypeAlias = Callable[["Context"], WidgetOutput]


# Widgets recebem o contexto e devolvem texto, uma lista de textos ou None para se ocultarem.
# functools.partial permite configurar opções do widget sem criar wrappers na barra.
def folder(ctx: Context, icon: str = "") -> str:
	title = draw_title({"title": (ctx.tab or {}).get("title"), "cwd": (ctx.window or {}).get("cwd")})
	return color(icon, BLUE) + color(title, CYAN)


def openvpn(ctx: Context, label: str = "openvpn: ") -> str:
	return color(label, BLUE) + (color("on", GREEN) if openvpn_on() else color("off", RED))


def hostname(ctx: Context) -> str:
	return color(socket.gethostname().split(".")[0], CYAN)


def local_ip(ctx: Context) -> str | None:
	ip = local_ip_address()
	return color(ip, BLUE) if ip else None


def atuin(ctx: Context, icon: str = "", every: float = ATUIN_EVERY) -> str | None:
	count = background_value("atuin", atuin_commands, every)
	return color(f"{icon}{count}", BLUE) if count else None


def git(ctx: Context, symbol: str = BRANCH_SYMBOL) -> str | None:
	return git_status(ctx.cwd, symbol)


def _collect(widgets: Iterable[Widget], ctx: Context) -> list[str]:
	items: list[str] = []
	for widget in widgets:
		output = widget(ctx)
		if not output:
			continue
		items.extend([output] if isinstance(output, str) else output)
	return items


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


def render_bar(left: Iterable[Widget], right: Iterable[Widget] = (), sep: str = " ") -> None:
	ctx = Context()
	draw(_collect(left, ctx), _collect(right, ctx), sep=sep)


def loop(render: Callable[[], None], interval: float = 5.0) -> None:
	signal.signal(signal.SIGHUP, lambda *_: os.execv(sys.executable, [sys.executable, *sys.argv]))
	sys.stdout.write("\x1b[?25l\x1b[?7l")  # esconde o cursor e desliga a quebra automática de linha
	try:
		while True:
			try:
				render()
			except (OSError, ValueError, LookupError, TypeError, AttributeError) as error:
				draw([color(f"erro na barra: {error!r}", RED)], [])
			time.sleep(interval)
	except KeyboardInterrupt:
		sys.stdout.write("\x1b[?25h\x1b[?7h")


def run_bar(left: Iterable[Widget], right: Iterable[Widget] = (), sep: str = " ", interval: float = 5.0) -> None:
	left, right = list(left), list(right)
	loop(lambda: render_bar(left, right, sep), interval)
