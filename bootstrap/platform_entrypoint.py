#!/usr/bin/env /opt/homebrew/bin/python3
from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

from bootstrap.context import resolve_profile, select_config_path
from bootstrap.platform_bootstrap import platform_bootstrap
from cli.bin.common import dotfiles_dry_run

logging.basicConfig(level=logging.INFO, stream=sys.stdout)
logger = logging.getLogger()


def run_platform_entrypoint(
	platform_name: str,
	description: str,
	profile: str | None = None,
	host: str | None = None,
	config: str | Path | None = None,
	dry_run: bool = False,
) -> int:
	_ = description
	try:
		resolved_profile = resolve_profile(profile, platform_name=platform_name)
	except ValueError as exc:
		logger.info(str(exc))
		return 1

	if config is None:
		config_path = select_config_path(platform_name, resolved_profile, host=host)
	else:
		config_path = Path(config).expanduser()

	if not config_path.exists():
		logger.info("bootstrap config not found: %s", config_path)
		return 1

	os.environ["DOTFILES_OS_PROFILE"] = resolved_profile
	os.environ["DOTFILES_PLATFORM"] = platform_name

	result = platform_bootstrap(
		config_path,
		dry_run=dry_run,
		profile=resolved_profile,
		platform_name=platform_name,
	)
	if result == 0:
		logger.info(
			"Bootstrap finished (platform=%s, profile=%s, config=%s).",
			platform_name,
			resolved_profile,
			config_path,
		)
	return result


def main(platform_name: str, description: str) -> int:
	profile = os.environ.get("DOTFILES_OS_PROFILE") or None
	host = os.environ.get("DOTFILES_BOOTSTRAP_HOST") or None
	config = os.environ.get("DOTFILES_BOOTSTRAP_CONFIG") or None
	dry_run = dotfiles_dry_run()
	return run_platform_entrypoint(
		platform_name,
		description,
		profile=profile,
		host=host,
		config=config,
		dry_run=dry_run,
	)
