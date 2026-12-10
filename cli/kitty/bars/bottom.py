#!/usr/bin/env python3
from __future__ import annotations

import os
from pathlib import Path
import time

from common import FG, agent_statuses, color, draw, focused_tab_and_window, kitty_state, loop, run

DOCKER_EVERY = 30.0

_docker: dict = {"at": 0.0, "value": None}


STARSHIP_CONFIG = Path.home() / "dotfiles/cli/starship/theme/starship.toml"
GIT_MODULES = ("git_branch", "git_commit", "git_metrics", "git_state", "git_status")


def git_status(cwd: str | None) -> str | None:
	if not cwd or run(["git", "-C", cwd, "rev-parse", "--is-inside-work-tree"]) != "true":
		return None
	env = {**os.environ, "STARSHIP_CONFIG": str(STARSHIP_CONFIG)}
	parts = []
	for module in GIT_MODULES:
		output = run(["starship", "module", module, "--path", cwd], env=env, strip=False)
		if output:
			parts.append(output)
	return "".join(parts) or None


def docker_status() -> str | None:
	now = time.monotonic()
	if now - _docker["at"] >= DOCKER_EVERY:
		_docker["at"] = now
		output = run(["docker", "ps", "-q"])
		_docker["value"] = None if output is None else str(len(output.splitlines()))
	value = _docker["value"]
	return None if value is None else color(f"docker: {value}", FG)


def render() -> None:
	state = kitty_state()
	_, window = focused_tab_and_window(state)
	cwd = (window or {}).get("cwd")
	git = git_status(cwd)
	docker = docker_status()
	left = [*([git] if git else []), *([docker] if docker else []), *agent_statuses(state)]
	draw(left, [])


if __name__ == "__main__":
	loop(render, interval=5.0)
