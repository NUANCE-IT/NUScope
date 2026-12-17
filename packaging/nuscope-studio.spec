# PyInstaller build for the NUScope Studio desktop app (macOS .app, Windows folder for the installer).
#   pyinstaller packaging/nuscope-studio.spec --noconfirm
# The format readers (RosettaSciIO), codecs and Zarr parts are loaded by name at run time, so PyInstaller cannot see
# them: they are listed here, and `--self-test` imports every one of them in the finished app.
import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_all, collect_data_files, collect_submodules, copy_metadata

HERE = Path(SPECPATH)
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "src"))
from nuscope import __version__  # noqa: E402

datas = collect_data_files("nuscope")                           # Studio front end
datas += collect_data_files("skimage", includes=["**/*.pyi"])   # scikit-image's lazy loader reads its .pyi stubs
for dist in ("nuscope", "zarr", "numcodecs", "imageio", "imagecodecs", "dask", "fastapi", "uvicorn", "pywebview",
             "scikit-image", "rosettasciio", "EMDataBridge", "nuance-datacite", "globus-sdk"):
    try:
        datas += copy_metadata(dist)                            # entry points (zarr codecs) and version lookups
    except Exception:
        pass

binaries, hidden = [], []
for package in ("rsciio", "imagecodecs", "nuance_datacite", "globus_sdk"):
    d, b, h = collect_all(package, filter_submodules=lambda m: ".tests" not in m)
    datas, binaries, hidden = datas + d, binaries + b, hidden + h
datas = [d for d in datas if "/tests/" not in Path(d[0]).as_posix()]
hidden += collect_submodules("nuscope") + collect_submodules("uvicorn") + collect_submodules("numcodecs")
hidden += collect_submodules("zarr.codecs") + ["EMDataBridge", "EMDataBridge.identity", "python_multipart",
                                               "matplotlib.backends.backend_pdf", "matplotlib.backends.backend_svg"]

excludes = ["torch", "torchvision", "llama_cpp", "transformers", "IPython", "jupyter", "notebook", "pytest", "tkinter",
            "PyQt5", "PyQt6", "PySide2", "PySide6", "hyperspy", "pyvista", "vtk"]

a = Analysis([str(HERE / "launch.py")], pathex=[str(ROOT / "src")], datas=datas, binaries=binaries,
             hiddenimports=hidden, excludes=excludes, runtime_hooks=[str(HERE / "rthook_rsciio.py")], noarchive=False)
pyz = PYZ(a.pure)
icon = HERE / "icons" / ("nuscope-studio.icns" if sys.platform == "darwin" else "nuscope-studio.ico")
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="NUScope Studio", console=False, icon=str(icon),
          upx=False, argv_emulation=False)
coll = COLLECT(exe, a.binaries, a.datas, name="NUScope Studio", upx=False)

if sys.platform == "darwin":
    app = BUNDLE(coll, name="NUScope Studio.app", icon=str(icon), bundle_identifier="edu.northwestern.nuance.nuscope-studio",
                 version=__version__,
                 info_plist={"CFBundleShortVersionString": __version__, "CFBundleVersion": __version__,
                             "NSHighResolutionCapable": True, "LSMinimumSystemVersion": "12.0",
                             "NSHumanReadableCopyright": "Roberto dos Reis, NUANCE Center, Northwestern University"})
