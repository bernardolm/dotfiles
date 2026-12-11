#!/usr/bin/env /opt/homebrew/bin/python3
from __future__ import annotations

import os

from bootstrap.bootstrap_flow import bootstrap_flow
from cli.bin.common import dotfiles_dry_run


def main() -> int:
	profile = os.environ.get("DOTFILES_OS_PROFILE") or None
	dry_run = dotfiles_dry_run()
	return bootstrap_flow(install_packages=True, link=False, profile=profile, dry_run=dry_run)


if __name__ == "__main__":
	raise SystemExit(main())
