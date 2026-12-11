#!/usr/bin/env /opt/homebrew/bin/python3
from __future__ import annotations

from pathlib import Path


def repo_root() -> Path:
	return Path.home() / "dotfiles"
