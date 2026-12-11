#!/usr/bin/env /opt/homebrew/bin/python3
from __future__ import annotations

from common import DIM, atuin, color, hostname, local_ip, openvpn, run_bar

# Widgets are rendered in list order. Move one between LEFT and RIGHT, or reorder it.
LEFT = [hostname, local_ip, atuin, openvpn]
RIGHT = []

if __name__ == "__main__":
	run_bar(LEFT, RIGHT, sep=color(" • ", DIM), interval=2.0)
