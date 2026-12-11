#!/usr/bin/env /opt/homebrew/bin/python3
from __future__ import annotations

from bars.common import BARS, dock_launch_args, find_socket, kitten


def main() -> None:
	target = find_socket()
	window = kitten("launch", "--type=os-window", "--cwd=current", target=target)
	for edge in BARS:
		kitten(*dock_launch_args(edge, match=f"window_id:{window}"), target=target)


if __name__ == "__main__":
	main()
