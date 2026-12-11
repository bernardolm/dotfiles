#!/usr/bin/env /opt/homebrew/bin/python3
from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

from bootstrap.ensure_symlink import ensure_symlink
from bootstrap.repo_root import repo_root
from cli.bin.common import dotfiles_dry_run

logging.basicConfig(level=logging.INFO, stream=sys.stdout)
logger = logging.getLogger()


def ensure_delta_config(platform_name: str, dry_run: bool = False) -> None:
	root = repo_root()
	delta_src = root / "cli/git/gitconfig.delta"
	delta_dest = Path.home() / ".config/git/delta.conf"

	if platform_name in {"darwin", "wsl", "ubuntu", "linux", "alpine"}:
		if not delta_src.exists():
			logger.info("warning: delta source not found, skipping: %s", delta_src)
			return
		ensure_symlink(delta_src, delta_dest, dry_run=dry_run)
		return

	if delta_dest.exists() and not dry_run:
		delta_dest.unlink()


def main() -> int:
	platform_name = (os.environ.get("DOTFILES_PLATFORM") or "").strip().lower()
	if not platform_name:
		logger.info("warning: DOTFILES_PLATFORM not set; ensure_delta_config skipped.")
		return 0
	dry_run = dotfiles_dry_run()
	ensure_delta_config(platform_name, dry_run=dry_run)
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
