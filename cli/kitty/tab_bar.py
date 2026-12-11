from __future__ import annotations

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

_spec = spec_from_file_location("bars_common", Path(__file__).resolve().parent / "bars" / "common.py")
_common = module_from_spec(_spec)
_spec.loader.exec_module(_common)

draw_title = _common.draw_tab_title
