#!/usr/bin/env /opt/homebrew/bin/python3
from __future__ import annotations

from pathlib import Path
from typing import Any

try:
	import yaml  # type: ignore
except ImportError:
	yaml = None


def load_config(path: Path) -> dict[str, Any]:
	content = path.read_text(encoding="utf-8", errors="ignore")
	if yaml is None:
		return _parse_simple_yaml(content)
	try:
		data = yaml.safe_load(content)
	except yaml.YAMLError:
		return _parse_simple_yaml(content)
	return data if isinstance(data, dict) else {}


_LIST_SECTIONS = {"packages", "go-packages", "python-packages", "uv-tools"}
_MAP_SECTIONS = {"envs", "aliases", "path", "symbolic_links"}


def _parse_simple_yaml(content: str) -> dict[str, Any]:
	data: dict[str, Any] = {}
	current_section = ""
	current_pkg: dict[str, Any] | None = None

	for raw in content.splitlines():
		line = raw.split("#", 1)[0].rstrip()
		if not line.strip():
			continue
		indent = len(line) - len(line.lstrip())
		stripped = line.strip()

		if indent == 0:
			current_pkg = None
			if stripped.endswith(":"):
				key = stripped[:-1].strip()
				if key in _LIST_SECTIONS | _MAP_SECTIONS:
					data[key] = {} if key in _MAP_SECTIONS else []
					current_section = key
				else:
					data[key] = ""
					current_section = ""
			else:
				if ":" in stripped:
					key, value = stripped.split(":", 1)
					data[key.strip()] = value.strip()
				current_section = ""
			continue

		if current_section in _MAP_SECTIONS:
			if ":" in stripped:
				key, value = stripped.split(":", 1)
				data.setdefault(current_section, {})[key.strip()] = value.strip()
			continue

		if current_section in _LIST_SECTIONS:
			if stripped.startswith("-"):
				item = stripped[1:].strip()
				if item.endswith(":"):
					name = item[:-1].strip()
					current_pkg = {"name": name}
					data.setdefault(current_section, []).append(current_pkg)
				else:
					data.setdefault(current_section, []).append(item)
					current_pkg = None
			else:
				if current_pkg is not None and ":" in stripped:
					key, value = stripped.split(":", 1)
					current_pkg[key.strip()] = value.strip()
			continue

	return data
