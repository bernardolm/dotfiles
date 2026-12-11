#!/usr/bin/env /opt/homebrew/bin/python3
from __future__ import annotations

from bootstrap.platform_entrypoint import run_platform_entrypoint

if __name__ == "__main__":
	raise SystemExit(run_platform_entrypoint("windows", "Windows bootstrap."))
