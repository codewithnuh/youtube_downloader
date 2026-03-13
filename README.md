# YouTube Downloader – Setup & Build Guide

A modern, dark-mode YouTube Downloader built with Python + Flet.

---

## Prerequisites

- Python 3.11 or 3.12 (recommended)
- FFmpeg installed and added to PATH
- pip / virtual environments

---

## 1. Install FFmpeg (Windows)

FFmpeg must be installed and available in your system PATH.

**Option A – winget (easiest):**
```
winget install Gyan.FFmpeg
```

**Option B – Manual:**
1. Download from https://ffmpeg.org/download.html
2. Extract to `C:\ffmpeg`
3. Add `C:\ffmpeg\bin` to your Windows PATH environment variable
4. Verify: open CMD and run `ffmpeg -version`

---

## 2. Set Up the Python Environment

```bash
# Create a virtual environment
python -m venv venv

# Activate it (Windows CMD)
venv\Scripts\activate

# Activate it (PowerShell)
venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

---

## 3. Run the Application

```bash
# Make sure venv is activated, then:
python main.py
```

The app window will open immediately.

---

## 4. Using the App

1. **Paste a YouTube URL** into the URL field
2. Click **Fetch Info** – the video title, thumbnail, and available qualities appear
3. **Select a quality** from the dropdown (e.g. 1080p MP4, 720p MP4, Audio Only)
4. Optionally click **Browse** to change the download folder (default: `~/Downloads/YTDownloader`)
5. Click **Download** – real-time progress bar shows speed, ETA, and percentage
6. Completed downloads appear in the **Downloaded Videos** library below
7. Click **Open** to play the file, or **Delete** to remove it from disk

---

## 5. Build a Windows .EXE

### Install PyInstaller

```bash
pip install pyinstaller
```

### Simple one-file build

```bash
cd youtube_downloader
pyinstaller --onefile --windowed --name "YouTubeDownloader" main.py
```

The `.exe` will be generated in the `dist/` folder.

### Build with FFmpeg bundled (recommended)

Download the FFmpeg static build (`ffmpeg.exe`, `ffprobe.exe`) and place them
in the project folder, then:

```bash
pyinstaller --onefile --windowed --name "YouTubeDownloader" ^
  --add-binary "ffmpeg.exe;." ^
  --add-binary "ffprobe.exe;." ^
  --add-data "*.py;." ^
  main.py
```

Then in `main.py` you can point yt-dlp to the bundled ffmpeg:
```python
import sys, os
if getattr(sys, 'frozen', False):
    base = sys._MEIPASS
    os.environ["PATH"] = base + os.pathsep + os.environ["PATH"]
```

> **Note:** Flet has its own preferred packaging tool:
> ```bash
> flet build windows
> ```
> This creates a proper Windows installer and is the recommended approach for
> distributing Flet apps. Run it from the project root after installing
> `flet-cli` (`pip install flet-cli`).

---

## Project Structure

```
youtube_downloader/
├── main.py           – Flet application, layout, and event handlers
├── video_info.py     – YouTube metadata fetching via yt-dlp
├── downloader.py     – Background download + FFmpeg merge management
├── file_manager.py   – Library scanning, persistence, and file deletion
├── ui_components.py  – Reusable styled Flet controls and colour palette
└── requirements.txt  – Python dependencies
```

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `ffmpeg not found` | Install FFmpeg and add its `bin` folder to PATH |
| `No module named 'flet'` | Activate venv and run `pip install -r requirements.txt` |
| Download fails with format error | Some videos restrict certain qualities. Try a lower resolution. |
| Flet window blank on launch | Ensure you are on Flet 0.25.x; upgrade with `pip install flet==0.25.2` |
