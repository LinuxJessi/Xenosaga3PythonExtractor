# Installing the kit

This page gets the kit running on your computer: the ready-made Windows app,
or Python on Windows, macOS and Linux. It also explains the warning Windows
shows the first time, and what you see when the app opens.

**In short:** on Windows, download the release zip, extract it and
double-click `gui.exe`. On a Mac or Linux, install Python 3, then
double-click the launcher. Either way the kit opens as a page in your web
browser. The page only listens on your own computer (`127.0.0.1`); nothing
is reachable from the internet.

## Windows: the ready-made app (easiest)

The Windows release zip holds everything: Python, the packages, ffmpeg and
7-Zip. Nothing else to install. (Available since v0.2.3.)

1. Download
   **[the latest Windows release zip](https://github.com/LinuxJessi/Xenosaga3PythonExtractor/releases/latest)**:
   look for `Xenosaga3-Extractor-X.Y.Z-win64.zip` under *Assets* (about 95 MB).
2. Right-click it and choose **Extract All…**, anywhere you have space.
   Extracting matters: double-clicking `gui.exe` from inside the zip preview
   will *not* work.
3. Double-click **`gui.exe`**. The first time, Windows says "Windows
   protected your PC". Click **More info**, then **Run anyway**. Why it
   warns is explained [below](#why-windows-warns-the-first-time).

Your browser opens on the kit's page. The *Environment* panel on the right
should show the five Python packages (numpy, Pillow, capstone, fonttools,
uharfbuzz), ffmpeg and 7-Zip in green, all bundled. You do not need any of
the Python steps further down.

### Why Windows warns the first time

The download is not signed with a paid Microsoft code-signing certificate,
so SmartScreen calls it "unrecognized". That is a reputation check, not a
malware verdict. The file is exactly the one GitHub Actions built from the
source in this repository (build log:
`https://github.com/LinuxJessi/Xenosaga3PythonExtractor/actions`).

What the build does to keep the warning small:

* **No installer**, just a zip you extract. Installers set off heavier
  SmartScreen checks than plain zips.
* **No UPX packing** of the programs. UPX is the strongest "this is
  malware" signal for most antivirus engines.
* **Full Windows version information** on both `.exe` files, so
  *Properties ▸ Details* shows a real name and description.
* **One-folder layout**: nothing is unpacked to `%TEMP%` at start-up, which
  is what one-file bundles do and what gets flagged most.
* **Reproducible from GitHub Actions**: you can compare your download with
  the workflow's published file.

Still on the list: the free [SignPath.io OSS programme](https://signpath.org/)
or [Azure Trusted Signing](https://learn.microsoft.com/en-us/azure/trusted-signing/)
(about $10 a month). Either would remove the warning.

If you would rather not click through, use the manual install below or run
from source.

## Windows: manual install

1. Install **Python 3.9 or newer** from <https://www.python.org/downloads/>.
   **Tick "Add Python to PATH"** on the first installer screen. Forgetting
   this is the most common reason the kit "won't launch".
2. **Double-click `launch.bat`.** The first time, it checks for the five
   Python packages the kit needs (numpy, Pillow, capstone, fonttools,
   uharfbuzz). If your Python lacks any, it makes a private environment in
   `.venv\` beside the launcher and installs `requirements.txt` there. Later
   runs reuse it. Then it prints the address it uses and opens your browser.
   Leave the console window open while you use the kit: closing it stops the
   kit.
3. *(For sound and movies in `browse`)* install **ffmpeg**. Easiest:
   <https://www.gyan.dev/ffmpeg/builds/>, the "release essentials" zip,
   unpacked so the program is at `C:\ffmpeg\bin\ffmpeg.exe`, or
   `winget install Gyan.FFmpeg`. Both are found automatically.
4. *(Only for the older `prep` pipeline)* install **7-Zip** from
   <https://www.7-zip.org/>. The commands that read the disc image directly
   (`list`, `dump`, `model`, `text-export`, ...) do not need it.
5. *(Optional, for models)* install **Blender** from <https://www.blender.org/>.
   The kit finds it in its usual place. The `.glb` model files also open in
   any other glTF viewer ([BLENDER.md](BLENDER.md)).

## macOS

1. Install **Python 3** if you don't have it (`brew install python`, or from
   python.org).
2. If you like: `brew install ffmpeg` (sound and movies), `brew install p7zip`
   (only for `prep`) and Blender (`brew install --cask blender`).
3. **Once:** open Terminal in the kit's folder and run
   `chmod +x launch.command`. Finder won't let you double-click it otherwise.
4. **Double-click `launch.command`.** Like `launch.bat`, the first run
   installs the five packages into `.venv/` if your Python lacks any of them.
   Terminal prints the address and your browser opens.

## Linux

1. `sudo apt install python3 python3-venv ffmpeg p7zip-full` (or your
   distribution's equivalent; `python3-venv` lets the launcher make `.venv/`).
2. **Once:** `chmod +x launch.sh` in a terminal.
3. **Double-click `launch.sh`** in your file manager (choose "Run" if it
   asks), or run `./launch.sh`. The first run installs the packages into
   `.venv/` when needed.

## What you see when it opens

The **Environment** panel on the right shows Python, the kit's command line,
the five packages with their versions (red means missing: run the launcher
again, or `python -m pip install -r requirements.txt`), ffmpeg, Blender and
7-Zip. Below that it lists every Episode III disc it found near the kit,
grouped by version: the USA pair, the Japanese pair and the May 2006
prototype. Each is recognised from the disc's own serial number and program
(see `region.py`). When it finds more than one version, **Fill disc fields
with** picks which one fills in the disc fields. Commands that rewrite a disc
image in place never get your original filled in: give them a copy.

The main area has **one card per command**, grouped into sections: Disc,
Browse, Models, Text & translation, Fonts & scripts, Modding, Diagnostics
(and Other for anything new). The cards are built from the command line's own
options when the app starts, so every option is there, and a command added
later shows up by itself. Click a card's header to open it. **Show command**
shows the exact command line without running it; a real run streams its
output into the Output panel.

A good first run: **region** (which version each disc is), then **dump** or
**list**, then **browse**, **models** or **text-export**.

**To stop the kit**, close the terminal or console window the launcher
opened, or press Ctrl+C in it.

## What the kit needs

* **Python** 3.9 or newer (Windows, macOS, Linux or WSL).
* **Python packages, all required** (`requirements.txt`): numpy, Pillow,
  capstone, fonttools, uharfbuzz. The launchers install them into `.venv/`
  the first time if your Python lacks any. From a terminal:

  ```bash
  python -m pip install -r requirements.txt
  ```

  No command quietly does a worse job when one is missing:
  `python cli.py self-test` fails, and `cli.py` refuses to run other commands
  while a module cannot be loaded.
* **ffmpeg**: for sound (`.adx`) and movies (`.sfd`) in `browse`. Static
  builds work fine; pass `--ffmpeg /path/to/ffmpeg` if it is not on `PATH`.
* **7-Zip**: only for the older `prep` / `code-extract` pipeline
  ([MANUAL-PIPELINE.md](MANUAL-PIPELINE.md)). On Windows install 7-Zip; on
  macOS and Linux, `p7zip`. Pass `--sevenzip /path/to/7z` if it is not on
  `PATH`.
* **Blender** (optional): for opening the models ([BLENDER.md](BLENDER.md)).

## The launchers

| System | File | Notes |
|---|---|---|
| Windows | `launch.bat` | Uses the `py` launcher or `python` on PATH; makes `.venv\` the first time if needed. |
| macOS | `launch.command` | First time: `chmod +x launch.command`. Opens in Terminal; makes `.venv/` if needed. |
| Linux | `launch.sh` | First time: `chmod +x launch.sh`. Makes `.venv/` if needed. |

The launcher makes sure the packages are installed, starts a small web
server on a free port and opens your browser. It is plain HTTP, bound only to
`127.0.0.1`, and requests from other web sites are refused, so nothing
reaches the network.

You can also start it directly (with the packages installed):

```bash
python gui.py              # opens your default browser
python gui.py --no-browser # just print the address
PORT=8080 python gui.py    # pick the port
python gui.py --self-test  # check the cards, the disc detection and the packages
```

## Questions

**Does the kit change my disc images?** Reading never does. `patch` writes
into copies. Only the older `repack-*` and `chr-iso-*` commands edit an image
in place, so give them a copy.

**Can I run scan and extract again after editing the manifest?** Yes. `scan`
gives the same result every time, and `extract` overwrites the files it
writes. (Both are part of the [older pipeline](MANUAL-PIPELINE.md).)

**Is the data fair use?** Jessi owns physical copies of both discs; the
extraction here is for personal archival and study. The kit ships no game
data: you need your own discs.
