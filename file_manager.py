"""
file_manager.py
Manages the downloaded files library - scanning, listing, and deleting files.
"""

import json
import os
from pathlib import Path
from typing import Optional


# Supported media extensions we track
MEDIA_EXTENSIONS = {".mp4", ".mp3", ".webm", ".mkv", ".m4a", ".opus"}

# JSON library file stored in the output folder
LIBRARY_FILENAME = ".ytdl_library.json"


def load_library(output_dir: str) -> list[dict]:
    """
    Load the downloaded video library from JSON file in output_dir.
    Also scans directory for new files not yet in the library.
    Returns a list of video info dicts.
    """
    library_path = os.path.join(output_dir, LIBRARY_FILENAME)
    library = {}

    # Load existing saved library
    if os.path.exists(library_path):
        try:
            with open(library_path, "r", encoding="utf-8") as f:
                saved = json.load(f)
                for item in saved:
                    fp = item.get("filepath", "")
                    if fp and os.path.exists(fp):
                        library[fp] = item
        except Exception:
            pass

    # Scan directory for any media files not yet tracked
    try:
        for filename in os.listdir(output_dir):
            if filename.startswith("."):
                continue
            ext = Path(filename).suffix.lower()
            if ext not in MEDIA_EXTENSIONS:
                continue
            filepath = os.path.join(output_dir, filename)
            if filepath not in library:
                stat = os.stat(filepath)
                library[filepath] = {
                    "filepath": filepath,
                    "filename": filename,
                    "title": Path(filename).stem,
                    "resolution": _guess_resolution(filename),
                    "filesize": _format_filesize(stat.st_size),
                    "thumbnail": "",
                }
    except Exception:
        pass

    return list(library.values())


def add_to_library(output_dir: str, entry: dict):
    """Add or update a file entry in the library JSON."""
    library_path = os.path.join(output_dir, LIBRARY_FILENAME)
    library = {}

    if os.path.exists(library_path):
        try:
            with open(library_path, "r", encoding="utf-8") as f:
                saved = json.load(f)
                for item in saved:
                    fp = item.get("filepath", "")
                    if fp:
                        library[fp] = item
        except Exception:
            pass

    filepath = entry.get("filepath", "")
    if filepath:
        library[filepath] = entry

    try:
        with open(library_path, "w", encoding="utf-8") as f:
            json.dump(list(library.values()), f, indent=2, ensure_ascii=False)
    except Exception:
        pass


def delete_file(filepath: str) -> tuple[bool, str]:
    """
    Delete a file from disk.
    Returns (success, error_message).
    """
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
            return True, ""
        return False, "File not found."
    except Exception as e:
        return False, str(e)


def get_file_size(filepath: str) -> str:
    """Return human-readable file size for a given path."""
    try:
        size = os.path.getsize(filepath)
        return _format_filesize(size)
    except Exception:
        return "Unknown"


def _format_filesize(size_bytes: int) -> str:
    if size_bytes >= 1024 ** 3:
        return f"{size_bytes / (1024**3):.2f} GB"
    if size_bytes >= 1024 ** 2:
        return f"{size_bytes / (1024**2):.1f} MB"
    return f"{size_bytes / 1024:.0f} KB"


def _guess_resolution(filename: str) -> str:
    """Try to guess resolution from filename."""
    lower = filename.lower()
    for res in ["2160p", "1440p", "1080p", "720p", "480p", "360p", "240p"]:
        if res in lower:
            return res
    if ".mp3" in lower or "audio" in lower:
        return "Audio"
    return "Unknown"
