"""Capture the software environment used for this run.

Run from the project root:
    uv run python src/05_environment_report.py

Writes results/autonomous/environment.json so the versions quoted in run_metadata.md can be
checked from a file rather than copied by hand.
"""

from __future__ import annotations

import json
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "autonomous"


def version(package: str) -> str | None:
    try:
        module = __import__(package)
    except Exception:
        return None
    return getattr(module, "__version__", None)


def main() -> None:
    packages = ["pandas", "numpy", "scipy", "matplotlib", "statsmodels"]
    try:
        uv_version = subprocess.run(
            ["uv", "--version"], capture_output=True, text=True, check=True
        ).stdout.strip()
    except Exception as error:  # uv may not be on PATH in another environment
        uv_version = f"unavailable: {error}"

    report = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python_version": sys.version,
        "python_executable": sys.executable,
        "platform": platform.platform(),
        "uv_version": uv_version,
        "packages": {name: version(name) for name in packages},
        "command": "uv run python src/05_environment_report.py",
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "environment.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
