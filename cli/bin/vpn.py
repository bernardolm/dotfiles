#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import subprocess

CONFIG_DIR = Path.home() / "sync/personal/vpn/acao"
OPENVPN = "/opt/homebrew/opt/openvpn/sbin/openvpn"


def main() -> int:
	if input("Iniciar a VPN? [y/N] ").strip().lower() != "y":
		return 0
	subprocess.run(["killall", "-9", "openvpn"], capture_output=True)
	return subprocess.run(
		[
			"sudo", OPENVPN,
			"--allow-deprecated-insecure-static-crypto",
			"--auth-user-pass", str(CONFIG_DIR / "openvpn.auth"),
			"--config", str(CONFIG_DIR / "openvpn.ovpn"),
			"--mute-replay-warnings",
			"--pull",
			"--verb", "1",
		],
		cwd=Path.home(),
	).returncode


if __name__ == "__main__":
	raise SystemExit(main())
