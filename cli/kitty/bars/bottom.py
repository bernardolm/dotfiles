#!/usr/bin/env /opt/homebrew/bin/python3
from __future__ import annotations

from common import DIM, color, folder, git, run_bar

# Widgets are rendered in list order. Move one between LEFT and RIGHT, or reorder it.
LEFT = [folder, git]
RIGHT = []

if __name__ == "__main__":
	run_bar(LEFT, RIGHT, sep=color(" • ", DIM), interval=5.0)
