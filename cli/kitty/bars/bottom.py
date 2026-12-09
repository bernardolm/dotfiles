#!/usr/bin/env python3
"""Barra inferior do kitty: git do diretório focado, Docker e status dos agentes."""
from __future__ import annotations

import time

from common import FG, GREEN, YELLOW, agent_statuses, color, draw, focused_tab_and_window, kitty_state, loop, run

DOCKER_EVERY = 30.0

_docker: dict = {"at": 0.0, "value": None}


def git_status(cwd: str | None) -> str | None:
	"""Branch e mudanças do diretório; None quando não é um repositório (nada é mostrado)."""
	if not cwd:
		return None
	branch = run(["git", "-C", cwd, "rev-parse", "--abbrev-ref", "HEAD"])
	if not branch:
		return None
	dirty = run(["git", "-C", cwd, "status", "--porcelain"], timeout=5.0)
	if dirty:
		return color(f"{branch} ✎ {len(dirty.splitlines())}", YELLOW)
	return color(f"{branch} ✔ limpo", GREEN)


def docker_status() -> str | None:
	"""Containers rodando; None quando o Docker não responde (nada é mostrado)."""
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
