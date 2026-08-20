# LibreOfficeTransfer

**Windows desktop app** (Python + tkinter standard library, Acrylic glass UI) that batch-converts LibreOffice documents (`.odt` / `.ods` / `.odp`) to Office formats (`.docx` / `.xlsx` / `.pptx`) and **saves them right next to the original files** — ready to hand out.

> Why it exists: LibreOffice saves documents as ODF (.odt) by default, but WPS Office (especially older versions) has poor ODF support and shows garbage text. The simple fix: convert to .docx before sending. This tool does that in one click.

## UI

- Regular window (native title bar) + pure-black theme, rounded widgets, zero accent colors
- **Acrylic glass effect** via `SetWindowCompositionAttribute` (same approach as multi_timer, verified on Windows 11); applied automatically after the window shows, falls back gracefully
- **Bilingual (Chinese/English)**: pick your language on first launch (remembered), switch anytime in Settings with instant effect
- App icon: `app/assets/LibreOfficeTransfer.ico` (regenerate with `make_icon.py`)

## Dependencies

Only **LibreOffice** (`soffice.exe` command line) is required at runtime:

- Install from <https://www.libreoffice.org/download>
- The app auto-detects it (registry / Program Files / PATH); if it lives somewhere unusual, set the `soffice.exe` path manually in Settings.

## Run

```bat
cd /d D:\MyProjects\LibreOfficeTransfer
.venv\Scripts\python.exe main.py
```

(The `.venv` already has everything installed — no pip needed. On a new machine or after deleting `.venv`, recreate it:

```bat
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

)

## Usage

1. Click **Choose Files…** to pick one or more `.odt/.ods/.odp` files (drag & drop works too)
2. Click **Convert**
3. Results are written **next to the originals** (e.g. `homework.odt` → `homework.docx`), with per-file results in the log

Conversion rules: `.odt → .docx`, `.ods → .xlsx`, `.odp → .pptx`.

## FAQ

- **"LibreOffice not found"?** Make sure it's installed; if it still isn't detected, pick `soffice.exe` manually in Settings.
- **Conversion hangs for a while?** The first conversion initializes LibreOffice, so slowness is normal; it times out after 120 s (adjustable in Settings).
- **Does it conflict with an open LibreOffice?** No — every conversion runs in its own isolated user profile, so it never interferes with documents you're editing.
- **Will complex layouts break?** `.odt → .docx` uses LibreOffice's official export and is fine in most cases; for very complex layouts, open the result once and check before sending.

## Building a standalone exe (optional)

```bat
.venv\Scripts\python.exe -m pip install pyinstaller
.venv\Scripts\python.exe -m PyInstaller -F -w -n LibreOfficeTransfer --collect-submodules features --add-data "features;features" --add-data "app/assets;app/assets" --version-file version_info.txt --icon app\assets\LibreOfficeTransfer.ico main.py
```

The executable lands in `dist/` and runs on any machine that has LibreOffice installed.

## Credits

The layered + feature-plugin (`features/` packs) architecture is inspired by **Ghost Downloader**.

## Author's words

This is my second open-source project, also built with AI helping me debug programs and fix bugs. As I said in my first project, I'm just a Chinese middle-school student, so please don't hold high expectations. If you expect me to fix these bugs in time, I'm afraid I probably have no time to fix them. Excuse me!!! 🙏
