#!/usr/bin/env /opt/homebrew/bin/python3
from __future__ import annotations

import logging
import os
import shlex
import shutil
import subprocess
import sys
import sysconfig
from pathlib import Path
from typing import Any

from bootstrap.load_config import load_config
from bootstrap.run import run
from cli.bin.common import dotfiles_dry_run, is_falsey, is_truthy

logging.basicConfig(level=logging.INFO, stream=sys.stdout)
logger = logging.getLogger()

# top-level config sections listing packages for a single manager: section -> (manager, executable)
_MANAGER_SECTIONS = {
	"go-packages": ("go", "go"),
	"python-packages": ("pip", sys.executable),
	"uv-tools": ("uv", "uv"),
}

_PACKAGE_OPTION_KEYS = {
	"name",
	"action",
	"manager",
	"command",
	"curl_url",
	"url",
	"dest",
	"version",
	"profiles",
	"exclude_profiles",
	"platforms",
	"exclude_platforms",
	"optional",
	"classic",
}


def platform_bootstrap(
	config_path: Path,
	dry_run: bool = False,
	profile: str | None = None,
	platform_name: str | None = None,
) -> int:
	if not config_path.exists():
		logger.info("config not found: %s", config_path)
		return 1

	config = load_config(config_path)
	if not isinstance(config, dict):
		logger.info("invalid config format: %s", config_path)
		return 1

	resolved_profile = (profile or os.environ.get("DOTFILES_OS_PROFILE", "desktop")).strip().lower()
	resolved_platform = (platform_name or os.environ.get("DOTFILES_PLATFORM", "")).strip().lower()

	_apply_envs(config.get("envs", {}))

	default_manager = str(config.get("package-manager", "")).strip()
	packages = config.get("packages", [])
	if not isinstance(packages, list):
		logger.info("invalid 'packages' section: expected list")
		return 1

	sections: list[tuple[list[Any], str]] = [(packages, default_manager)]
	for section, (manager, executable) in _MANAGER_SECTIONS.items():
		items = config.get(section) or []
		if not isinstance(items, list):
			logger.info("invalid '%s' section: expected list", section)
			return 1
		if items and shutil.which(executable) is None:
			logger.info("warning: %s executable not found; skipping '%s'.", executable, section)
			continue
		sections.append((items, manager))

	failures = 0
	for items, manager in sections:
		for item in items:
			pkg = _normalize_package(item)
			if not pkg:
				continue
			if not _is_package_enabled(pkg, profile=resolved_profile, platform_name=resolved_platform):
				continue
			ok = _apply_package(pkg, manager, dry_run=dry_run)
			if not ok:
				failures += 1

	if failures:
		logger.info("platform bootstrap finished with %s failure(s).", failures)
		return 1
	return 0


def _apply_envs(envs: Any) -> None:
	if not isinstance(envs, dict):
		return

	for key, value in envs.items():
		if isinstance(value, dict):
			_apply_envs(value)
			continue
		if not isinstance(key, str):
			continue
		if key.isdigit():
			continue
		os.environ[key] = os.path.expandvars(os.path.expanduser(str(value)))


def _normalize_package(item: Any) -> dict[str, Any] | None:
	if isinstance(item, str):
		return {"name": item}
	if not isinstance(item, dict):
		return None

	pkg = dict(item)
	if "name" in pkg:
		pkg["name"] = str(pkg["name"]).strip()
		return pkg

	package_keys: list[tuple[str, Any]] = []
	for raw_key in pkg:
		key = str(raw_key).strip()
		if key.lower() in _PACKAGE_OPTION_KEYS:
			continue
		package_keys.append((key, raw_key))

	if len(package_keys) == 1:
		package_name, raw_package_key = package_keys[0]
		package_value = pkg.pop(raw_package_key, None)
		normalized: dict[str, Any] = {}
		if isinstance(package_value, dict):
			normalized.update(package_value)
		normalized.update(pkg)
		normalized["name"] = package_name
		return normalized

	return pkg


def _is_package_enabled(pkg: dict[str, Any], profile: str, platform_name: str) -> bool:
	profiles = _to_str_set(pkg.get("profiles"))
	exclude_profiles = _to_str_set(pkg.get("exclude_profiles"))
	platforms = _to_str_set(pkg.get("platforms"))
	exclude_platforms = _to_str_set(pkg.get("exclude_platforms"))

	if profiles and profile not in profiles:
		return False
	if profile in exclude_profiles:
		return False

	if platforms and platform_name and platform_name not in platforms:
		return False
	return not (platform_name and platform_name in exclude_platforms)


def _to_str_set(value: Any) -> set[str]:
	if value is None:
		return set()
	if isinstance(value, str):
		item = value.strip()
		if not item:
			return set()
		if item.startswith("[") and item.endswith("]"):
			inner = item[1:-1].strip()
			if not inner:
				return set()
			result: set[str] = set()
			for part in inner.split(","):
				text = part.strip().strip('"').strip("'").lower()
				if text:
					result.add(text)
			return result
		return {item.lower()}
	if isinstance(value, (list, tuple, set)):
		result: set[str] = set()
		for item in value:
			text = str(item).strip().lower()
			if text:
				result.add(text)
		return result
	return set()


def _apply_package(pkg: dict[str, Any], default_manager: str, dry_run: bool = False) -> bool:
	optional = _to_bool(pkg.get("optional"))
	command = pkg.get("command")
	if command:
		ok = _run_shell_command(str(command), dry_run=dry_run)
		return _finalize_result(ok, label="command", optional=optional)

	name = str(pkg.get("name", "")).strip()
	if not name:
		return True

	manager = str(pkg.get("manager", default_manager)).strip().lower()
	action = str(pkg.get("action", "install")).strip().lower()

	if manager == "curl":
		url = str(pkg.get("curl_url") or pkg.get("url") or "").strip()
		if not url:
			logger.info("warning: curl package without url: %s", name)
			return _finalize_result(False, label=name, optional=optional)
		if action != "install":
			logger.info("warning: unsupported curl action '%s' for %s; skipping", action, name)
			return True
		ok = _run_shell_command(f"curl -fsSL {shlex.quote(url)} | sh", dry_run=dry_run)
		return _finalize_result(ok, label=name, optional=optional)

	if manager == "git":
		ok = _apply_git_package(name, pkg, action=action, dry_run=dry_run)
		return _finalize_result(ok, label=name, optional=optional)

	cmd = _build_manager_cmd(manager, action, name, pkg)
	if not cmd:
		logger.info(
			"warning: unsupported manager/action for package '%s' (%s/%s); skipping",
			name,
			manager,
			action,
		)
		return True

	try:
		run(cmd, check=True, dry_run=dry_run)
		return True
	except (subprocess.CalledProcessError, OSError) as exc:
		logger.info("error: command failed for package '%s': %s", name, exc)
		return _finalize_result(False, label=name, optional=optional)


def _finalize_result(ok: bool, label: str, optional: bool) -> bool:
	if ok:
		return True
	if optional:
		logger.info("warning: optional package failed or skipped: %s", label)
		return True
	return False


def _run_shell_command(command: str, dry_run: bool = False) -> bool:
	if os.name == "nt":
		shell_cmd = ["powershell", "-NoProfile", "-Command", command]
	else:
		shell_cmd = ["/bin/sh", "-lc", command]
	try:
		run(shell_cmd, check=True, dry_run=dry_run)
		return True
	except (subprocess.CalledProcessError, OSError) as exc:
		logger.info("error: shell command failed: %s", exc)
		return False


def _apply_git_package(name: str, pkg: dict[str, Any], action: str, dry_run: bool = False) -> bool:
	if action in {"remove", "uninstall"}:
		logger.info("warning: git uninstall is not supported for %s; skipping", name)
		return True
	if action != "install":
		logger.info("warning: unsupported git action '%s' for %s; skipping", action, name)
		return True

	url = str(pkg.get("url", "")).strip()
	if not url:
		logger.info("warning: git package without url: %s", name)
		return False

	dest_raw = str(pkg.get("dest", "")).strip()
	dest = _expand_dest_path(dest_raw) if dest_raw else (Path.home() / ".local/src" / name)

	try:
		if dest.exists():
			git_dir = dest / ".git"
			if not git_dir.exists():
				logger.info("warning: destination exists but is not a git repository: %s", dest)
				return False
			run(
				["git", "-C", str(dest), "pull", "--ff-only"],
				check=True,
				dry_run=dry_run,
			)
			return True

		run(["git", "clone", url, str(dest)], check=True, dry_run=dry_run)
		return True
	except (subprocess.CalledProcessError, OSError) as exc:
		logger.info("error: git command failed for package '%s': %s", name, exc)
		return False


def _expand_dest_path(value: str) -> Path:
	expanded = os.path.expanduser(os.path.expandvars(value))
	return Path(expanded)


def _build_manager_cmd(manager: str, action: str, name: str, pkg: dict[str, Any]) -> list[str]:
	if manager == "brew":
		if action == "install":
			return ["brew", "install", name]
		if action in {"remove", "uninstall"}:
			return ["brew", "uninstall", name]
		return []

	if manager == "brew-cask":
		if action == "install":
			return ["brew", "install", "--cask", name]
		if action in {"remove", "uninstall"}:
			return ["brew", "uninstall", "--cask", name]
		return []

	if manager == "apt":
		sudo = [] if _can_run_without_sudo() else ["sudo"]
		if action == "install":
			return [*sudo, "apt-get", "install", "-y", name]
		if action == "purge":
			return [*sudo, "apt-get", "purge", "-y", name]
		if action in {"remove", "uninstall"}:
			return [*sudo, "apt-get", "remove", "-y", name]
		return []

	if manager == "pkg":
		if action == "install":
			return ["pkg", "install", "-y", name]
		if action in {"remove", "uninstall"}:
			return ["pkg", "uninstall", "-y", name]
		return []

	if manager == "pip":
		if action == "install":
			# PEP 668 (brew/apt python) blocks global installs; fall back to the user site
			extra = ["--user", "--break-system-packages"] if _python_externally_managed() else []
			return [sys.executable, "-m", "pip", "install", *extra, name]
		if action in {"remove", "uninstall"}:
			return [sys.executable, "-m", "pip", "uninstall", "-y", name]
		return []

	if manager == "snap":
		sudo = [] if _can_run_without_sudo() else ["sudo"]
		if action == "install":
			classic = _to_bool(pkg.get("classic"))
			args = [*sudo, "snap", "install", name]
			if classic:
				args.append("--classic")
			return args
		if action in {"remove", "uninstall"}:
			return [*sudo, "snap", "remove", name]
		return []

	if manager == "go":
		version = str(pkg.get("version", "latest")).strip()
		suffix = f"@{version}" if "@" not in name else ""
		if action == "install":
			return ["go", "install", f"{name}{suffix}"]
		return []

	if manager == "uv":
		if action == "install":
			return ["uv", "tool", "install", name]
		if action in {"remove", "uninstall"}:
			return ["uv", "tool", "uninstall", name]
		return []

	if manager == "npm":
		if action == "install":
			return ["npm", "install", "-g", name]
		if action in {"remove", "uninstall"}:
			return ["npm", "uninstall", "-g", name]
		return []

	if manager == "winget":
		base = ["winget"]
		if action == "install":
			return [
				*base,
				"install",
				"--id",
				name,
				"--accept-source-agreements",
				"--accept-package-agreements",
			]
		if action in {"remove", "uninstall"}:
			return [*base, "uninstall", "--id", name]
		return []

	if manager == "mas":
		if action == "install":
			return ["mas", "install", name]
		if action in {"remove", "uninstall"}:
			return ["mas", "uninstall", name]
		return []

	return []


def _python_externally_managed() -> bool:
	return (Path(sysconfig.get_path("stdlib")) / "EXTERNALLY-MANAGED").exists()


def _to_bool(value: Any, default: bool = False) -> bool:
	if isinstance(value, bool):
		return value
	if value is None:
		return default
	text = str(value).strip().lower()
	if is_truthy(text):
		return True
	if is_falsey(text):
		return False
	return default


def _can_run_without_sudo() -> bool:
	if os.name == "nt":
		return True
	if hasattr(os, "geteuid") and os.geteuid() == 0:
		return True
	return shutil.which("sudo") is None


def main() -> int:
	config_value = os.environ.get("DOTFILES_BOOTSTRAP_CONFIG", "").strip()
	if not config_value:
		logger.info("error: DOTFILES_BOOTSTRAP_CONFIG not set.")
		return 1
	profile = os.environ.get("DOTFILES_OS_PROFILE", "desktop")
	platform_name = os.environ.get("DOTFILES_PLATFORM", "")
	dry_run = dotfiles_dry_run()
	return platform_bootstrap(
		Path(config_value).expanduser(),
		dry_run=dry_run,
		profile=profile,
		platform_name=platform_name,
	)


if __name__ == "__main__":
	raise SystemExit(main())
