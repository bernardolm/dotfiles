#!/usr/bin/env python3
from __future__ import annotations

import re
import socket
import time

from common import BLUE, CYAN, GREEN, RED, color, draw, focused_tab_and_window, loop, run

ATUIN_EVERY = 60.0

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


def atuin_lines() -> str | None:
	now = time.monotonic()
	if now - _atuin["at"] >= ATUIN_EVERY:
		_atuin["at"] = now
		output = run(["atuin", "stats"], timeout=10.0) or ""
		match = re.search(r"Unique commands:\s+(\d+)", output)
		_atuin["value"] = match.group(1) if match else None
	return _atuin["value"]


def render() -> None:
	tab, _ = focused_tab_and_window()
	title = (tab or {}).get("title") or "-"
	left = [
		color("workspace:", BLUE),
		color(f"{title}", CYAN),
		color("vpn:", BLUE),
		color("on", GREEN) if vpn_on() else color("off", RED),
	]
	ip, lines = local_ip(), atuin_lines()
	right = [
		color(hostname(), CYAN),
		*([color(ip, BLUE)] if ip else []),
		*([color(f"atuin: {lines}", BLUE)] if lines else []),
	]
	draw(left, right)


if __name__ == "__main__":
	loop(render, interval=1.0)
