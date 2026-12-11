from __future__ import annotations

import os
import sys
from pathlib import Path

__all__ = ["default_code_cli_locations"]


def default_code_cli_locations() -> list[Path]:
	locations: list[Path] = []

	if sys.platform in {"win32", "cygwin"}:
		env_paths = [
			os.environ.get("LOCALAPPDATA"),
			os.environ.get("PROGRAMFILES"),
			os.environ.get("PROGRAMFILES(X86)"),
		]
		suffixes = [
			Path("Programs/Microsoft VS Code/bin/code.cmd"),
			Path("Programs/Microsoft VS Code Insiders/bin/code-insiders.cmd"),
			Path("VSCodium/bin/codium.cmd"),
			Path("Microsoft VS Code/bin/code.cmd"),
			Path("Microsoft VS Code Insiders/bin/code-insiders.cmd"),
		]
		for base in env_paths:
			if not base:
				continue
			base_path = Path(base)
			for suffix in suffixes:
				locations.append(base_path / suffix)
		return locations

	if sys.platform == "darwin":
		locations.extend(
			[
				Path("/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code"),
				Path("/Applications/Visual Studio Code - Insiders.app/Contents/Resources/app/bin/code-insiders"),
				Path("/Applications/VSCodium.app/Contents/Resources/app/bin/codium"),
				Path.home() / "Applications/Visual Studio Code.app/Contents/Resources/app/bin/code",
				Path.home() / "Applications/Visual Studio Code - Insiders.app/Contents/Resources/app/bin/code-insiders",
				Path.home() / "Applications/VSCodium.app/Contents/Resources/app/bin/codium",
			]
		)
		return locations

	locations.extend(
		[
			Path("/usr/bin/code"),
			Path("/usr/bin/code-insiders"),
			Path("/usr/bin/codium"),
			Path("/snap/bin/code"),
			Path("/snap/bin/code-insiders"),
			Path("/snap/bin/codium"),
		]
	)
	return locations
