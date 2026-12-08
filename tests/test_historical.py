"""Original runner/hash contracts execute against their exact original source tree."""
from pathlib import Path
import subprocess
import sys
import unittest


class HistoricalTests(unittest.TestCase):
    def test_original_full_suite_in_pinned_checkout(self):
        root = Path(__file__).resolve().parents[1]
        subprocess.run([sys.executable, str(root / "tools/check_historical.py")], check=True)
