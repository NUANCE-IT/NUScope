"""Runs at start-up of the packaged app: let RosettaSciIO find all of its format readers.

It lists them by walking its own folder with os.walk, which skips linked folders. In a macOS bundle most of
those folders are links (Contents/Frameworks -> Contents/Resources), so only a few readers would be found.
"""
import os

_walk = os.walk
os.walk = lambda top, topdown=True, onerror=None, followlinks=False: _walk(top, topdown, onerror, True)
try:
    import rsciio._io_plugins  # noqa: F401  (fills IO_PLUGINS)
finally:
    os.walk = _walk
