#!/usr/bin/env /opt/homebrew/bin/python3
from __future__ import annotations

import logging
import os
import subprocess
import sys
from pathlib import Path

logging.basicConfig(level=logging.INFO, stream=sys.stdout)
logger = logging.getLogger()

APP = Path("/Applications/Cloudflare WARP.app")
WARP_CLI = APP / "Contents/Resources/warp-cli"
DAEMON = "com.cloudflare.1dot1dot1dot1.macos.warp.daemon"
UPDATER = "com.cloudflare.warp.updater"
LOGIN_ITEM = "com.cloudflare.1dot1dot1dot1.macos.loginlauncherapp"
DAEMON_PLIST = Path(f"/Library/LaunchDaemons/{DAEMON}.plist")
UID = os.getuid()


def run(command: list[str], check: bool = False) -> int:
	logger.info("%s %s", "$", " ".join(command))
	return subprocess.run(command, check=check).returncode


def running(pattern: str) -> bool:
	return subprocess.run(["pgrep", "-f", pattern], capture_output=True, check=False).returncode == 0


def status() -> None:
	logger.info(
		"app:     %s",
		"rodando" if running("Cloudflare WARP.app/Contents/MacOS") else "fechado",
	)
	logger.info("serviço: %s", "rodando" if running("Resources/CloudflareWARP") else "parado")


def off() -> None:
	if WARP_CLI.exists() and running("Resources/CloudflareWARP"):
		run([str(WARP_CLI), "disconnect"])
	run(["osascript", "-e", 'tell application "Cloudflare WARP" to quit'])
	for label in (UPDATER, DAEMON):
		run(["sudo", "launchctl", "bootout", f"system/{label}"])
		run(["sudo", "launchctl", "disable", f"system/{label}"])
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
		logger.info(__doc__)
		return 1
	actions[sys.argv[1]]()
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
