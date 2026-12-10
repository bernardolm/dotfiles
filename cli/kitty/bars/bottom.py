#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path

from common import agent_statuses, draw, focused_tab_and_window, kitty_state, loop, run

BRANCH_SYMBOL = ""


def git_state(git_dir: Path) -> str | None:
	def read(path: Path) -> str:
		try:
			return path.read_text().strip()
		except OSError:
			return ""

	for folder, label in (("rebase-merge", "REBASING"), ("rebase-apply", "REBASING")):
		if (git_dir / folder).is_dir():
			current = read(git_dir / folder / ("msgnum" if folder == "rebase-merge" else "next"))
			total = read(git_dir / folder / ("end" if folder == "rebase-merge" else "last"))
			return f"({label} {current}/{total})" if current and total else f"({label})"
	for name, label in (
		("MERGE_HEAD", "MERGING"),
		("CHERRY_PICK_HEAD", "CHERRY-PICKING"),
		("REVERT_HEAD", "REVERTING"),
		("BISECT_LOG", "BISECTING"),
	):
		if (git_dir / name).exists():
			return f"({label})"
	return None


def git_status(cwd: str | None) -> str | None:
	if not cwd:
		return None
	info = run(["git", "-C", cwd, "rev-parse", "--is-inside-work-tree", "--absolute-git-dir"])
	if not info or not info.startswith("true"):
		return None
	git_dir = Path(info.splitlines()[1])

	output = run(["git", "-C", cwd, "status", "--porcelain=v2", "--branch", "--show-stash"], timeout=5.0)
	if output is None:
		return None

	branch, oid, ahead, behind, stash = "", "", 0, 0, 0
	conflicted = deleted = renamed = modified = staged = untracked = False
	for line in output.splitlines():
		if line.startswith("# branch.head "):
			branch = line.split(" ", 2)[2]
		elif line.startswith("# branch.oid "):
			oid = line.split(" ", 2)[2]
		elif line.startswith("# branch.ab "):
			_, _, plus, minus = line.split()
			ahead, behind = int(plus[1:]), int(minus[1:])
		elif line.startswith("# stash "):
			stash = int(line.split()[2])
		elif line.startswith("u "):
			conflicted = True
		elif line.startswith("? "):
			untracked = True
		elif line[:2] in ("1 ", "2 "):
			index, worktree = line[2], line[3]
			renamed |= line[0] == "2"
			deleted |= "D" in (index, worktree)
			modified |= worktree in "MT"
			staged |= index in "AMCT"

	parts = []
	if branch == "(detached)":
		parts.append(f"{BRANCH_SYMBOL} HEAD ({oid[:4]})")
	else:
		parts.append(f"{BRANCH_SYMBOL} {branch}")

	numstat = run(["git", "-C", cwd, "diff", "--numstat"], timeout=5.0) or ""
	added = removed = 0
	for line in numstat.splitlines():
		columns = line.split("\t")
		added += int(columns[0]) if columns[0].isdigit() else 0
		removed += int(columns[1]) if columns[1].isdigit() else 0
	metrics = (f"+{added}" if added else "") + (f"-{removed}" if removed else "")
	if metrics:
		parts.append(metrics)

	if state := git_state(git_dir):
		parts.append(state)

	symbols = ""
	symbols += "=" if conflicted else ""
	symbols += f"${stash}" if stash else ""
	symbols += "✘" if deleted else ""
	symbols += "»" if renamed else ""
	symbols += "!" if modified else ""
	symbols += "+" if staged else ""
	symbols += "?" if untracked else ""
	if ahead and behind:
		symbols += f"⇕⇡{ahead}⇣{behind}"
	elif ahead:
		symbols += f"⇡{ahead}"
	elif behind:
		symbols += f"⇣{behind}"
	if symbols:
		parts.append(f"[{symbols}]")

	return " ".join(parts)


def render() -> None:
	state = kitty_state()
	_, window = focused_tab_and_window(state)
	cwd = (window or {}).get("cwd")
	git = git_status(cwd)
	left = [*([git] if git else []), *agent_statuses(state)]
	draw(left, [])


if __name__ == "__main__":
	loop(render, interval=0.5)
