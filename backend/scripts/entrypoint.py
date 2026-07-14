#!/usr/bin/env python

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    os.chdir(ROOT)
    data_dir = Path("/data")
    if data_dir.exists() or str(os.environ.get("DATABASE_URL", "")).startswith("sqlite:////data"):
        data_dir.mkdir(parents=True, exist_ok=True)

    subprocess.check_call([sys.executable, "-m", "alembic", "upgrade", "head"])
    if os.environ.get("RUN_SEED_ON_STARTUP", "").lower() in {"1", "true", "yes"}:
        subprocess.check_call([sys.executable, "seed.py", "--force"])

    port = os.environ.get("PORT", "8000")
    os.execvp(
        sys.executable,
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "0.0.0.0",
            "--port",
            port,
        ],
    )


if __name__ == "__main__":
    main()
