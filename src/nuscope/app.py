"""NUScope Studio desktop app: the Studio in its own window.

    nuscope app [folder]        # or the installed "NUScope Studio" app

The Studio server runs inside the app on 127.0.0.1, on a free port, and the window is the system web view
(WebKit on macOS, Edge WebView2 on Windows). With no folder given, a start page offers recent folders and a
folder picker; File > Open Folder switches at any time. Without pywebview installed, the Studio opens in the
default browser instead. NUScope-TOMO's desktop app works the same way.

Created by Roberto dos Reis (@rmsreis), NUANCE Center, Northwestern University.
"""
from __future__ import annotations

import html
import json
import os
import socket
import sys
import threading
import time
from pathlib import Path
from typing import Optional

from . import __version__

NAME = "NUScope Studio"
HOME = Path(os.environ.get("NUSCOPE_HOME", Path.home() / ".nuscope")).expanduser()
CONFIG = HOME / "app.json"
MAX_RECENT = 8
MIN_READERS = 35             # RosettaSciIO has 39; a bundle that finds far fewer is broken
# Readers that cannot load beside NUScope: ZSPY needs Zarr 2, USID needs pyUSID.
KNOWN_GAPS = {"rsciio.zspy", "rsciio.usid"}


# ------------------------------------------------------------------ recent folders
def recent() -> list[str]:
    """Recent data folders that still exist, newest first."""
    try:
        items = json.loads(CONFIG.read_text(encoding="utf-8")).get("recent", [])
    except (OSError, ValueError, AttributeError):
        return []
    return [p for p in items if isinstance(p, str) and Path(p).is_dir()][:MAX_RECENT]


def remember(folder: str | Path) -> None:
    p = str(Path(folder).resolve())
    items = [p, *[q for q in recent() if q != p]][:MAX_RECENT]
    HOME.mkdir(parents=True, exist_ok=True)
    CONFIG.write_text(json.dumps({"recent": items}, indent=2), encoding="utf-8")


# ------------------------------------------------------------------ the Studio server
def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Studio:
    """One Studio server at a time, in a background thread."""

    def __init__(self):
        self.server = None
        self.thread: Optional[threading.Thread] = None
        self.folder: Optional[Path] = None
        self.url: Optional[str] = None

    def open(self, folder: str | Path, timeout: float = 60, keep: bool = True) -> str:
        """Serve a data folder (or the folder a file is in) and return the Studio's address."""
        import uvicorn

        from .studio.server import create_app

        folder = Path(folder).expanduser().resolve()
        if folder.is_file():
            folder = folder.parent
        if not folder.is_dir():
            raise FileNotFoundError(f"Not a folder: {folder}")
        self.close()
        port = free_port()
        config = uvicorn.Config(create_app(folder), host="127.0.0.1", port=port, log_level="warning",
                                log_config=None)          # no console in a windowed app
        self.server = uvicorn.Server(config)
        self.thread = threading.Thread(target=self.server.run, name="studio", daemon=True)
        self.thread.start()
        end = time.time() + timeout
        while not self.server.started:
            if not self.thread.is_alive() or time.time() > end:
                raise RuntimeError(f"The Studio server did not start; see {HOME / 'app.log'}")
            time.sleep(0.05)
        self.folder, self.url = folder, f"http://127.0.0.1:{port}/"
        if keep:
            remember(folder)
        return self.url

    def close(self) -> None:
        if self.server is not None:
            self.server.should_exit = True
            if self.thread is not None:
                self.thread.join(timeout=10)
        self.server = self.thread = self.folder = self.url = None


# ------------------------------------------------------------------ pages shown before the Studio
_BASE_CSS = """:root { color-scheme: dark; }
body { margin: 0; height: 100vh; display: grid; place-items: center; background: #0d0d14; color: #e8e6f0;
  font: 14px/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }
"""


def start_page(items: list[str], error: str = "") -> str:
    rows = "".join(
        f'<button class="recent" onclick="pywebview.api.open({html.escape(json.dumps(p), quote=True)})">'
        f'<b>{html.escape(Path(p).name or p)}</b><small>{html.escape(p)}</small></button>' for p in items) \
        or '<p class="quiet">No recent folders yet.</p>'
    err = f'<p class="error">{html.escape(error)}</p>' if error else ""
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>{NAME}</title><style>{_BASE_CSS}
main {{ width: min(560px, 90vw); }}
h1 {{ font-size: 26px; margin: 0; }} h1 span {{ color: #a693d6; }}
.sub {{ color: #918da3; margin: 4px 0 28px; }}
.primary {{ all: unset; cursor: pointer; background: #4e2a84; color: #fff; padding: 10px 18px; border-radius: 8px;
  font-weight: 600; }} .primary:hover {{ background: #5f37a0; }}
button:focus-visible {{ outline: 2px solid #b6acd1; outline-offset: 2px; }}
h2 {{ font-size: 12px; letter-spacing: .08em; text-transform: uppercase; color: #918da3; margin: 30px 0 8px; }}
.recent {{ all: unset; cursor: pointer; display: block; box-sizing: border-box; width: 100%; padding: 9px 12px;
  border-radius: 8px; border: 1px solid #262433; margin-bottom: 6px; }}
.recent:hover {{ background: #191824; }} .recent b {{ display: block; }}
.recent small {{ color: #918da3; display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
.quiet {{ color: #918da3; }} .error {{ color: #f87171; }}
footer {{ margin-top: 34px; color: #7a768c; font-size: 12px; }}
</style></head><body><main>
<h1>NUScope <span>Studio</span></h1>
<p class="sub">Open, measure and sign electron-microscopy data · v{__version__}</p>
<button class="primary" onclick="pywebview.api.choose()">Open data folder…</button>
{err}<h2>Recent</h2>{rows}
<footer>Created by Roberto dos Reis (@rmsreis) · NUANCE Center, Northwestern University</footer>
</main></body></html>"""


def loading_page(folder: str | Path) -> str:
    name = html.escape(Path(folder).name or str(folder))
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>{NAME}</title><style>{_BASE_CSS}
body {{ text-align: center; }}
.ring {{ width: 34px; height: 34px; margin: 0 auto 16px; border: 3px solid #262433; border-top-color: #a693d6;
  border-radius: 50%; animation: spin 0.9s linear infinite; }} @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
small {{ color: #918da3; display: block; margin-top: 6px; }}
</style></head><body><div><div class="ring"></div>Opening <b>{name}</b>…
<small>The first time, macOS may ask to allow access to this folder.</small></div></body></html>"""


class Api:
    """Called from the start page and the menu."""

    def __init__(self, studio: Studio):
        self._studio = studio        # underscore: pywebview exposes public attributes to the page
        self._window = None

    def open(self, folder: str) -> None:
        self._window.load_html(loading_page(folder))
        try:
            url = self._studio.open(folder)
        except Exception as e:                    # back to the start page, with the reason
            self._window.load_html(start_page(recent(), f"Could not open {folder}: {e}"))
            return
        self._window.set_title(f"{NAME} · {self._studio.folder.name}")
        self._window.load_url(url)

    def choose(self) -> None:
        import webview
        dialog = getattr(webview, "FileDialog", None)
        kind = dialog.FOLDER if dialog else webview.FOLDER_DIALOG
        picked = self._window.create_file_dialog(kind)
        if picked:
            self.open(picked[0] if isinstance(picked, (list, tuple)) else picked)

    def home(self) -> None:
        self._studio.close()
        self._window.set_title(NAME)
        self._window.load_html(start_page(recent()))


# ------------------------------------------------------------------ entry point
def _quiet_streams() -> None:
    """A windowed app has no console: send output to ~/.nuscope/app.log."""
    if sys.stdout is None or sys.stderr is None or getattr(sys, "frozen", False):
        HOME.mkdir(parents=True, exist_ok=True)
        log = open(HOME / "app.log", "a", buffering=1, encoding="utf-8")
        sys.stdout = sys.stdout or log
        sys.stderr = log


def main(argv: Optional[list[str]] = None) -> int:
    import multiprocessing
    multiprocessing.freeze_support()
    _quiet_streams()
    args = [a for a in (sys.argv[1:] if argv is None else argv) if not a.startswith("-psn_")]  # macOS Finder adds -psn_
    if args and args[0] == "--self-test":
        return self_test(args[1] if len(args) > 1 else None)
    folder = args[0] if args else None
    studio = Studio()
    try:
        import webview
    except ImportError:
        return _browser(studio, folder)

    webview.settings["ALLOW_DOWNLOADS"] = True        # figures, tables and provenance are downloads
    api = Api(studio)
    # The window comes up at once; the folder opens in the background, so a slow disk (or a macOS
    # folder-access prompt) never leaves the app without a window.
    window = webview.create_window(NAME, html=loading_page(folder) if folder else start_page(recent()),
                                   js_api=api, width=1440, height=920, min_size=(960, 640))
    api._window = window

    def boot():
        if folder:
            api.open(folder)
    menu = []
    try:
        from webview.menu import Menu, MenuAction, MenuSeparator
        menu = [Menu("File", [MenuAction("Open Folder…", api.choose), MenuAction("Start Page", api.home),
                              MenuSeparator(), MenuAction("Reload", lambda: window.evaluate_js("location.reload()"))])]
    except ImportError:
        pass
    try:
        webview.start(boot, menu=menu) if menu else webview.start(boot)
    finally:
        studio.close()
    return 0


def self_test(report_path: Optional[str] = None) -> int:
    """Run the bundled Studio without a window and use it like a person would. For builds and CI.

    Opens a file, runs a Fourier transform and its radial profile, exports a figure, saves, signs and verifies,
    and imports every file-format reader, so a build that left something out fails here and not on someone's
    computer. Works in a temporary folder with a temporary signing key; your own key is not used.
    Writes one JSON line to ``report_path`` (default ~/.nuscope/self-test.json) and returns 0 when all of it worked.
    """
    import importlib
    import tempfile
    import urllib.request

    import numpy as np

    report: dict = {"version": __version__, "frozen": bool(getattr(sys, "frozen", False)), "ok": False}
    studio = Studio()
    saved = {k: os.environ.get(k) for k in ("EMDATABRIDGE_HOME",)}
    tmp = tempfile.TemporaryDirectory(prefix="nuscope-selftest-", ignore_cleanup_errors=True)
    try:
        os.environ["EMDATABRIDGE_HOME"] = str(Path(tmp.name) / "keys")
        import rsciio

        from . import Dataset, save
        from .integrity import create_key, verify

        create_key("NUScope self-test")
        data = Path(tmp.name) / "data"
        x = np.arange(128) * 0.02
        img = np.tile(np.cos(2 * np.pi * x / 0.2), (128, 1)).astype(np.float32)
        save(Dataset.from_array(img, pixel_size_nm=0.02, name="lattice"), data / "lattice.zarr")
        url = studio.open(data, keep=False)

        def get(path):
            return urllib.request.urlopen(url + path, timeout=120).read()

        def post(path, body):
            req = urllib.request.Request(url + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
            return json.loads(urllib.request.urlopen(req, timeout=120).read())

        page = get("").decode("utf-8")
        panel = len(get("assistant.js"))
        assistant = json.loads(get("api/assistant"))["state"]       # not_running where there is no Ollama
        ds = post("api/open", {"path": "lattice.zarr"})[0]
        fft = post(f"api/ds/{ds['id']}/run", {"op": "fft", "params": {}})["dataset"]
        prof = post(f"api/ds/{fft['id']}/run", {"op": "radial_profile", "params": {}})["rows"]
        period = max(prof[3:], key=lambda r: r[1])[3]
        pdf = get(f"api/ds/{fft['id']}/figure?fmt=pdf&dpi=72")
        formats = {f: verify(data / post(f"api/ds/{ds['id']}/save", {"format": f})["path"]).status
                   for f in ("h5", "tif", "zarr")}
        missing = {}
        for name in [p["api"] for p in rsciio.IO_PLUGINS] + ["globus_sdk", "nuance_datacite"]:
            try:
                importlib.import_module(name)
            except Exception as e:
                if name not in KNOWN_GAPS:
                    missing[name] = f"{type(e).__name__}: {e}"
        report.update(page=len(page), assistant=assistant, period_nm=round(period, 4), pdf_bytes=len(pdf),
                      saved=formats, readers=len(rsciio.IO_PLUGINS), missing=missing)
        report["ok"] = ("NUScope" in page and panel and assistant in ("ready", "not_running", "no_model")
                        and abs(period - 0.2) < 0.02 and pdf[:4] == b"%PDF"
                        and set(formats.values()) == {"signed"} and not missing
                        and len(rsciio.IO_PLUGINS) >= MIN_READERS)
    except Exception as e:
        report["error"] = f"{type(e).__name__}: {e}"
    finally:
        studio.close()
        for k, v in saved.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
        tmp.cleanup()
    line = json.dumps(report)
    print(line)
    out = Path(report_path) if report_path else HOME / "self-test.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(line, encoding="utf-8")
    return 0 if report["ok"] else 1


def _browser(studio: Studio, folder: Optional[str]) -> int:
    import webbrowser
    url = studio.open(folder or (recent() or ["."])[0])
    print(f"{NAME} → {url}   (data folder: {studio.folder})\n"
          'For a window of its own: pip install "nuscope[app]". Ctrl+C stops.')
    webbrowser.open(url)
    try:
        while studio.thread and studio.thread.is_alive():
            time.sleep(0.5)
    except KeyboardInterrupt:
        pass
    finally:
        studio.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
