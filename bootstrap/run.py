#!/usr/bin/env /opt/homebrew/bin/python3
from __future__ import annotations

import logging
import os
import shlex
import subprocess
import sys
from pathlib import Path

from cli.bin.common import dotfiles_dry_run, env_bool

logging.basicConfig(level=logging.INFO, stream=sys.stdout)
logger = logging.getLogger()


def run(
	cmd: list[str],
	check: bool = True,
	dry_run: bool = False,
	env: dict[str, str] | None = None,
	cwd: Path | None = None,
) -> int:
	if dry_run:
		logger.info("%s %s", "DRY-RUN:", " ".join(shlex.quote(part) for part in cmd))
		return 0

	completed = subprocess.run(cmd, check=False, env=env, cwd=str(cwd) if cwd else None)
	if check and completed.returncode != 0:
		raise subprocess.CalledProcessError(completed.returncode, cmd)
	return completed.returncode


def main() -> int:
	cmd_value = os.environ.get("DOTFILES_RUN_CMD", "").strip()
	if not cmd_value:
		logger.info("No command provided. Set DOTFILES_RUN_CMD.")
		return 1

	dry_run = dotfiles_dry_run()
	check = not env_bool("DOTFILES_RUN_NO_CHECK", default=False)
	cwd_value = os.environ.get("DOTFILES_RUN_CWD", "").strip()
	cwd = Path(cwd_value).expanduser() if cwd_value else None
	env = os.environ.copy()

	raw_env = os.environ.get("DOTFILES_RUN_ENV", "").strip()
	if raw_env:
		for item in raw_env.split(";;"):
			if "=" not in item:
				continue
			key, value = item.split("=", 1)
			env[key] = value

	cmd = shlex.split(cmd_value)
	return run(cmd, check=check, dry_run=dry_run, env=env, cwd=cwd)


if __name__ == "__main__":
	raise SystemExit(main())
