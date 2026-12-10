#!/usr/bin/env python3
"""Barra superior do kitty: contexto (aba) e VPN."""
from __future__ import annotations

from common import BLUE, GREEN, CYAN, RED, color, draw, focused_tab_and_window, loop, run


def vpn_on() -> bool:
	return run(["pgrep", "-x", "openvpn"]) is not None


def render() -> None:
	tab, _ = focused_tab_and_window()
	title = (tab or {}).get("title") or "-"
	left = [
		color(f"workspace:", BLUE),
		color(f"{title}", CYAN),
		color("vpn:", BLUE),
		color("on", GREEN) if vpn_on() else color("off", RED),
	]
	draw(left, [])


if __name__ == "__main__":
	loop(render, interval=1.0)
