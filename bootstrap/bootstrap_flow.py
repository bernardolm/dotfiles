#!/usr/bin/env /opt/homebrew/bin/python3
from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

from bootstrap.context import resolve_profile, select_config_path
from bootstrap.ensure_delta_config import ensure_delta_config
from bootstrap.install_zimfw import install_zimfw
from bootstrap.link_dotfiles import link_dotfiles
from bootstrap.platform_bootstrap import platform_bootstrap
from bootstrap.repo_root import repo_root
from bootstrap.update_zimfw import update_zimfw
from cli.bin.common import dotfiles_dry_run, is_falsey, is_truthy
from cli.bin.platform import platform

logging.basicConfig(level=logging.INFO, stream=sys.stdout)
logger = logging.getLogger()


def bootstrap_flow(install_packages: bool, link: bool, profile: str | None, dry_run: bool) -> int:
	platform_name = platform()
	resolved_platform = _resolve_platform_bootstrap(platform_name)
	if not resolved_platform:
		logger.info("unsupported platform for bootstrap: %s", platform_name)
		return 1

	try:
		resolved_profile = resolve_profile(profile, platform_name=resolved_platform)
	except ValueError as exc:
		logger.info(str(exc))
		return 1

	os.environ["DOTFILES_OS_PROFILE"] = resolved_profile
	os.environ["DOTFILES_PLATFORM"] = resolved_platform

	config_path = select_config_path(resolved_platform, resolved_profile)
	if not config_path.exists():
		logger.info("bootstrap config not found: %s", config_path)
		return 1

	if link:
		dotfiles_home = Path.home() / "dotfiles"
		link_dotfiles(
			dotfiles_home,
			platform_name=resolved_platform,
			profile=resolved_profile,
			dry_run=dry_run,
		)
		ensure_delta_config(resolved_platform, dry_run=dry_run)
		install_zimfw(dry_run=dry_run)
		update_zimfw(dry_run=dry_run)

	if install_packages:
		result = platform_bootstrap(
			config_path,
			dry_run=dry_run,
			profile=resolved_profile,
			platform_name=resolved_platform,
		)
		if result != 0:
			return result

	logger.info(
		"Bootstrap finished (platform=%s, profile=%s, config=%s).",
		resolved_platform,
		resolved_profile,
		config_path.relative_to(repo_root()),
	)
	return 0


def _resolve_platform_bootstrap(platform_name: str) -> str | None:
	if platform_name in {"darwin", "alpine", "ubuntu", "wsl", "windows"}:
		return platform_name
	if platform_name == "linux":
		return "ubuntu"
	return None


def _resolve_action_flags() -> tuple[bool, bool]:
	all_value = os.environ.get("DOTFILES_BOOTSTRAP_ALL")
	if is_truthy(all_value):
		return True, True

	install_value = os.environ.get("DOTFILES_BOOTSTRAP_INSTALL_PACKAGES")
	link_value = os.environ.get("DOTFILES_BOOTSTRAP_LINK")

	if install_value is None and link_value is None:
		return True, True

	install_packages = is_truthy(install_value)
	link = is_truthy(link_value)

	if is_falsey(install_value) and is_falsey(link_value):
		return False, False
	return install_packages, link


def main() -> int:
	profile = os.environ.get("DOTFILES_OS_PROFILE") or None
	dry_run = dotfiles_dry_run()
	install_packages, link = _resolve_action_flags()
	return bootstrap_flow(install_packages, link, profile, dry_run)


if __name__ == "__main__":
	raise SystemExit(main())
