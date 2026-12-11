#!/usr/bin/env /opt/homebrew/bin/python3
from __future__ import annotations

from pathlib import Path

from bootstrap.run import run
from cli.bin.common import dotfiles_dry_run
from cli.bin.platform import platform


def update_zimfw(dry_run: bool = False) -> None:
	if platform() == "windows":
		return

	zimfw = Path.home() / ".zim/zimfw.zsh"
	if not zimfw.exists():
		return

	run(
		["zsh", "-c", f"source '{zimfw}'; zimfw install -q"],
		check=False,
		dry_run=dry_run,
	)


def main() -> int:
	dry_run = dotfiles_dry_run()
	update_zimfw(dry_run=dry_run)
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
