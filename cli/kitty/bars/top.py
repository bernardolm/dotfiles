#!/usr/bin/env python3
from __future__ import annotations

import re
import socket
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common import BLUE, CYAN, DIM, GREEN, RED, color, draw, focused_tab_and_window, loop, run
from tab_bar import draw_title

ATUIN_EVERY = 60.0
SEPARATOR = " • "

_atuin: dict = {"at": -ATUIN_EVERY, "value": None}


def vpn_on() -> bool:
	return run(["pgrep", "-x", "openvpn"]) is not None


def hostname() -> str:
	return socket.gethostname().split(".")[0]


def local_ip() -> str | None:
	try:
		with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
			sock.connect(("192.0.2.1", 9))
			return sock.getsockname()[0]
	except OSError:
		return None


def _refresh_atuin() -> None:
	while True:
		output = run(["atuin", "stats"], timeout=30.0) or ""
		match = re.search(r"Unique commands:\s+(\d+)", output)
		_atuin["value"] = match.group(1) if match else None
		time.sleep(ATUIN_EVERY)


def atuin_lines() -> str | None:
	return _atuin["value"]


def render() -> None:
	tab, window = focused_tab_and_window()
	title = draw_title({"title": (tab or {}).get("title"), "cwd": (window or {}).get("cwd")})
	ip, lines = local_ip(), atuin_lines()
	items = [
		color("📁 ", BLUE) + color(title, CYAN),
		color("vpn: ", BLUE) + (color("on", GREEN) if vpn_on() else color("off", RED)),
		color(hostname(), CYAN),
		*([color(ip, BLUE)] if ip else []),
		*([color(f"📜 {lines}", BLUE)] if lines else []),
	]
	draw(items, [], sep=color(SEPARATOR, DIM))


if __name__ == "__main__":
	threading.Thread(target=_refresh_atuin, daemon=True).start()
	loop(render, interval=2.0)
