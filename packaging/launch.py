"""Entry point for the packaged NUScope Studio app (PyInstaller)."""
import sys

from nuscope.app import main

if __name__ == "__main__":
    sys.exit(main())
