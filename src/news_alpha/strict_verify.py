from __future__ import annotations

import runpy
from pathlib import Path


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    script = root / "scripts" / "strict_replay_verify.py"
    runpy.run_path(str(script), run_name="__main__")
    return 0
