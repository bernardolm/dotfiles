#!/usr/bin/env python3
from __future__ import annotations

import glob
import os
import subprocess

BARS = (("top", "top.py"), ("bottom", "bottom.py"))


def find_socket() -> str | None:
	if os.environ.get("KITTY_LISTEN_ON"):
		return os.environ["KITTY_LISTEN_ON"]
	for path in sorted(glob.glob("/tmp/kitty-*"), key=os.path.getmtime, reverse=True):
		target = f"unix:{path}"
		if subprocess.run(["kitten", "@", "--to", target, "ls"], capture_output=True).returncode == 0:
			return target
	return None


TARGET = find_socket()


def kitten(*args: str) -> str:
	command = ["kitten", "@", *(["--to", TARGET] if TARGET else []), *args]
	return subprocess.run(command, capture_output=True, text=True, check=True).stdout.strip()


def main() -> None:
	window = kitten("launch", "--type=os-window", "--cwd=current")
	for edge, script in BARS:
		kitten(
			"launch", "--type=os-window-dock", f"--dock-edge={edge}", "--dock-size=3", "--dock-skip-focus",
			f"--color={os.path.expanduser('~')}/.config/kitty/bars/{edge}.conf",
			"--spacing=padding=0", "--spacing=margin=0",
			f"--match=window_id:{window}",
			"sh", "-c", f'exec python3 "$HOME/.config/kitty/bars/{script}"',
		)


if __name__ == "__main__":
	main()
