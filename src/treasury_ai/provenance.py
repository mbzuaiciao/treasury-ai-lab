"""Explicit historical provenance, separate from current-source verification.

Frozen source hashes describe the original Git tree, never relocated source.
Research artifacts must also match the current checkout byte-for-byte.
"""
from functools import lru_cache
import hashlib
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
HISTORICAL_COMMIT = "2921b851e431b4738185cd1c69b986d3b6e1a8ae"


@lru_cache(maxsize=None)
def historical_bytes(name):
    return subprocess.check_output(
        ["git", "show", f"{HISTORICAL_COMMIT}:{name}"], cwd=ROOT)


def verify_inventory(root, inventory):
    """Check original hashes against original tree; check present artifact bytes too."""
    for name, expected in inventory.items():
        if root != ROOT:
            if hashlib.sha256((root / name).read_bytes()).hexdigest() != expected:
                raise ValueError(f"frozen artifact changed: {name}")
        original = historical_bytes(name)
        if hashlib.sha256(original).hexdigest() != expected:
            raise ValueError(f"historical frozen artifact changed: {name}")
        if name.startswith("experiments/"):
            if hashlib.sha256((root / name).read_bytes()).hexdigest() != expected:
                raise ValueError(f"frozen artifact changed: {name}")
