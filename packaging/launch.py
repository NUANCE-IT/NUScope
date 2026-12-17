"""Entry point for the packaged NUScope Studio app (PyInstaller)."""
import os
import sys
from pathlib import Path

# PyInstaller gives Matplotlib a new temporary folder at every launch, so the first figure export would wait for
# the font cache to be rebuilt each time. Keep it between launches.
home = Path(os.environ.get("NUSCOPE_HOME", Path.home() / ".nuscope")).expanduser()
os.environ["MPLCONFIGDIR"] = str(home / "matplotlib")

from nuscope.app import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
