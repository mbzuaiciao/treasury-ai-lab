"""Run unchanged pre-migration integrity tests in a disposable pinned Git checkout.

Local clone copies tracked files only. No credentials or execution authorizations
are supplied to runners; tests use mock transports and offline archived replay.
"""
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
COMMIT = "2921b851e431b4738185cd1c69b986d3b6e1a8ae"


def main():
    with tempfile.TemporaryDirectory(prefix="treasury-history-") as directory:
        checkout = Path(directory) / "repo"
        subprocess.run(["git", "clone", "--quiet", "--shared", "--no-checkout", str(ROOT), str(checkout)], check=True)
        subprocess.run(["git", "checkout", "--quiet", "--detach", COMMIT], cwd=checkout, check=True)
        subprocess.run([sys.executable, "-c", "import exp003_meta_runner as m; m.configure_local_ignore()"], cwd=checkout, check=True)
        subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"], cwd=checkout, check=True)
        for module in ("exp003", "exp003_v2"):
            subprocess.run([sys.executable, module + ".py", "--self-check"], cwd=checkout, check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["git", "diff", "--exit-code"], cwd=checkout, check=True)
        print(f"PASS: unchanged historical suite and self-checks at {COMMIT}")


if __name__ == "__main__":
    main()
