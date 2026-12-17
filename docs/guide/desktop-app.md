# Desktop app (macOS and Windows)

NUScope Studio also comes as an app you install like any other: no Python, no terminal.

| System | Download | Install |
|---|---|---|
| macOS 12+, Apple silicon | `NUScope-Studio-<version>-macos-arm64.dmg` | Open the disk image and drag NUScope Studio to Applications |
| macOS 12+, Intel | `NUScope-Studio-<version>-macos-x64.dmg` | Same |
| Windows 10/11, 64-bit | `NUScope-Studio-<version>-windows-x64-setup.exe` | Run it. It installs for your user only; no administrator rights needed |

Downloads are attached to each [GitHub release](https://github.com/NUANCE-IT/NUScope/releases), with their SHA-256
hashes in `SHA256SUMS.txt`.

## Using it

- The start page offers **Open data folder…** and your recent folders. **File > Open Folder…** switches at any time,
  and **File > Start Page** goes back.
- The Studio runs inside the app, on this computer only (127.0.0.1, a free port). Nothing is sent anywhere unless you
  open a Globus collection.
- **Save** writes to `nuscope_exports/` in the data folder. Figures and tables ask where to save.
- The app uses the same signing key and trusted keys as the `nuscope` command.
- The first time you open a folder in Documents, Desktop or Downloads, macOS asks to allow access. Allow it, or the
  files can't be read.
- Problems are written to `~/.nuscope/app.log` (on Windows, `C:\Users\<you>\.nuscope\app.log`).

For tomography there is a separate app, [NUScope-TOMO](https://github.com/NUANCE-IT/NUScope-TOMO/releases).

## First launch

The installers are not code-signed yet, so the system warns the first time:

- **macOS 15 and later:** "NUScope Studio Not Opened". Click **Done** (not Move to Trash), open **System Settings ›
  Privacy & Security**, scroll to Security, click **Open Anyway** and confirm with your password. Needed once.
- **macOS 14 and earlier:** right-click the app, choose **Open**, then **Open** again.
- **Windows:** SmartScreen shows "Windows protected your PC". Click **More info**, then **Run anyway**.

Signing removes these warnings. It needs an Apple Developer ID and a Windows code-signing certificate.

## Building it yourself

```bash
pip install ".[all,app]" pyinstaller
pyinstaller packaging/nuscope-studio.spec --noconfirm --distpath build/dist --workpath build/work
"build/dist/NUScope Studio.app/Contents/MacOS/NUScope Studio" --self-test
```

`--self-test` runs the finished app without a window: it opens a file, runs a Fourier transform, exports a figure,
saves, signs and verifies, and loads every format reader. On macOS, build on an APFS disk: an exFAT drive can't hold
the links inside an app.
