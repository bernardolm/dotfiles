#!/usr/bin/env python3
"""Liga e desliga o Cloudflare WARP sob demanda, para ele não iniciar sozinho.

Uso:
	warp.py off      desconecta, fecha o app e desabilita o início automático (pede sudo)
	warp.py on       habilita e inicia o serviço (pede sudo) e abre o app
	warp.py status   mostra se o app e o serviço estão rodando

O WARP se inicia sozinho por causa do daemon em /Library/LaunchDaemons
(RunAtLoad + KeepAlive, roda como root) e do item de login do app.
Sem o daemon rodando o app abre, mas não consegue conectar.
"""
from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys

APP = Path("/Applications/Cloudflare WARP.app")
WARP_CLI = APP / "Contents/Resources/warp-cli"
DAEMON = "com.cloudflare.1dot1dot1dot1.macos.warp.daemon"
UPDATER = "com.cloudflare.warp.updater"
LOGIN_ITEM = "com.cloudflare.1dot1dot1dot1.macos.loginlauncherapp"
DAEMON_PLIST = Path(f"/Library/LaunchDaemons/{DAEMON}.plist")
UID = os.getuid()


def run(command: list[str], check: bool = False) -> int:
	print("$", " ".join(command))
	return subprocess.run(command, check=check).returncode


def running(pattern: str) -> bool:
	return subprocess.run(["pgrep", "-f", pattern], capture_output=True).returncode == 0


def status() -> None:
	print(f"app:     {'rodando' if running('Cloudflare WARP.app/Contents/MacOS') else 'fechado'}")
	print(f"serviço: {'rodando' if running('Resources/CloudflareWARP') else 'parado'}")


def off() -> None:
	if WARP_CLI.exists() and running("Resources/CloudflareWARP"):
		run([str(WARP_CLI), "disconnect"])
	run(["osascript", "-e", 'tell application "Cloudflare WARP" to quit'])
	for label in (UPDATER, DAEMON):
		run(["sudo", "launchctl", "bootout", f"system/{label}"])
		run(["sudo", "launchctl", "disable", f"system/{label}"])
	# Item de login do app; se o macOS recusar, desligue em Ajustes do Sistema > Geral > Itens de Início de Sessão.
	run(["launchctl", "disable", f"gui/{UID}/{LOGIN_ITEM}"])
	status()


def on() -> None:
	run(["sudo", "launchctl", "enable", f"system/{DAEMON}"])
	run(["sudo", "launchctl", "bootstrap", "system", str(DAEMON_PLIST)])
	run(["open", str(APP)])
	status()


def main() -> int:
	actions = {"on": on, "off": off, "status": status}
	if len(sys.argv) != 2 or sys.argv[1] not in actions:
		print(__doc__)
		return 1
	actions[sys.argv[1]]()
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
