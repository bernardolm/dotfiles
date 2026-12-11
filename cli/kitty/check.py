#!/usr/bin/env /opt/homebrew/bin/python3
from __future__ import annotations

import importlib.util
import logging
import re
import shutil
import subprocess
import sys
from pathlib import Path

logging.basicConfig(level=logging.INFO, stream=sys.stdout)
logger = logging.getLogger()

ROOT = Path(__file__).resolve().parent
KITTY = shutil.which("kitty") or "/Applications/kitty.app/Contents/MacOS/kitty"
LOAD = (
	"import sys, kitty.config as c; e = []; o = c.load_config(sys.argv[-1], accumulate_bad_lines=e);"
	"print(o.startup_session or ''); print(o.listen_on); print(o.allow_remote_control);"
	"[print('BAD', b.file, b.number, b.line, b.exception) for b in e]"
)


def load_config() -> list[str]:
	result = subprocess.run(
		[KITTY, "+runpy", LOAD, str(ROOT / "kitty.conf")],
		capture_output=True,
		text=True,
		check=False,
	)
	return (
		result.stdout.splitlines() if result.returncode == 0 else [f"BAD kitty +runpy falhou: {result.stderr.strip()}"]
	)


def check_imports(path: Path) -> str | None:
	sys.path.insert(0, str(path.parent))
	try:
		spec = importlib.util.spec_from_file_location(path.stem, path)
		spec.loader.exec_module(importlib.util.module_from_spec(spec))
	except (
		ImportError,
		SyntaxError,
		OSError,
		AttributeError,
		NameError,
		TypeError,
		ValueError,
	) as error:
		return f"{path.relative_to(ROOT)} não carrega: {error!r}"
	finally:
		sys.path.pop(0)
	return None


def main() -> int:
	errors: list[str] = []
	lines = load_config()
	startup, listen_on, remote, *bad = (lines + ["", "", ""])[:3] + list(lines[3:])
	errors += [f"linha inválida: {' '.join(b.split()[1:])}" for b in bad if b.startswith("BAD")]

	if not startup or not Path(startup).is_file():
		errors.append(f"startup_session aponta para um arquivo que não existe: {startup or '(vazio)'}")
	if "{kitty_pid}" not in listen_on:
		errors.append(f"listen_on inválido (as barras leem o kitty por ele): {listen_on}")
	if remote == "no":
		errors.append("allow_remote_control está desligado (as barras não leem o estado do kitty)")

	for conf in ROOT.glob("*.conf"):
		for line in conf.read_text().splitlines():
			for target in re.findall(r"goto_session\s+(\S+\.kitty-session)", line):
				if not Path(target.replace("~", str(Path.home()))).is_file():
					errors.append(f"{conf.name}: atalho aponta para sessão inexistente: {target}")

	sessions = [Path(startup)] if startup and Path(startup).is_file() else []
	for session in sessions + list((ROOT / "sessions").glob("*.kitty-session")):
		for script in re.findall(r"bars/(\w+\.(?:py|conf))", session.read_text()):
			if not (ROOT / "bars" / script).is_file():
				errors.append(f"{session.name}: arquivo da barra não existe: bars/{script}")

	tab_bar = ROOT / "tab_bar.py"
	if not tab_bar.is_file():
		errors.append("tab_bar.py não está na raiz de cli/kitty (o kitty só o lê de lá)")
	for script in [
		tab_bar,
		ROOT / "new_window.py",
		*sorted((ROOT / "bars").glob("*.py")),
	]:
		if script.is_file() and (message := check_imports(script)):
			errors.append(message)

	if errors:
		logger.info("kitty: PROBLEMAS\n%s", "\n".join(f"  - {e}" for e in errors))
		return 1
	logger.info("kitty: config ok")
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
