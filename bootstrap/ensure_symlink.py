#!/usr/bin/env /opt/homebrew/bin/python3
from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

from cli.bin.common import dotfiles_dry_run

logging.basicConfig(level=logging.INFO, stream=sys.stdout)
logger = logging.getLogger()


def ensure_symlink(src: Path, dest: Path, dry_run: bool = False) -> None:
	if dry_run:
		if dest.exists() or dest.is_symlink():
			if dest.is_symlink():
				try:
					if dest.resolve() == src.resolve():
						return
				except OSError:
					pass
			backup = dest.with_suffix(dest.suffix + ".bak")
			logger.info("DRY-RUN: mv %s %s", dest, backup)
		logger.info("DRY-RUN: ln -s %s %s", src, dest)
		return

	dest.parent.mkdir(parents=True, exist_ok=True)
	if dest.exists() or dest.is_symlink():
		if dest.is_symlink():
			try:
				if dest.resolve() == src.resolve():
					return
			except OSError:
				pass
		backup = dest.with_suffix(dest.suffix + ".bak")
		dest.rename(backup)

	dest.symlink_to(src)


def main() -> int:
	src_value = os.environ.get("DOTFILES_SYMLINK_SRC", "").strip()
	dest_value = os.environ.get("DOTFILES_SYMLINK_DEST", "").strip()
	if not src_value or not dest_value:
		logger.info("error: defina DOTFILES_SYMLINK_SRC e DOTFILES_SYMLINK_DEST para usar este script.")
		return 1
	dry_run = dotfiles_dry_run()
	ensure_symlink(Path(src_value).expanduser(), Path(dest_value).expanduser(), dry_run=dry_run)
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
