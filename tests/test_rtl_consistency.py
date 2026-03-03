from pathlib import Path
import shutil
import subprocess
import sys

import pytest


@pytest.mark.skipif(
    shutil.which("verilator") is None or shutil.which("make") is None,
    reason="verilator/make not installed",
)
def test_python_rtl_consistency_vectors():
    root = Path(__file__).resolve().parents[1]
    script = root / "scripts" / "rtl_python_consistency.py"
    subprocess.run([sys.executable, str(script), "--samples", "64", "--seed", "20260303"], cwd=root, check=True)
