"""
downloader.py
Manages the video/audio download process using yt-dlp with real-time
progress reporting. FFmpeg is used automatically by yt-dlp for merging.
"""

import os
import threading
from pathlib import Path
from typing import Callable, Optional

import yt_dlp


class DownloadManager:
    """
    Handles downloading a YouTube video/audio in a background thread.
    Calls progress_callback with progress info dict during download.
    Calls completion_callback(filepath, error) when done.
    """

    def __init__(self):
        self._current_thread: Optional[threading.Thread] = None
        self._cancelled = False

    def download(
        self,
        url: str,
        format_info: dict,
        output_dir: str,
        progress_callback: Callable[[dict], None],
        completion_callback: Callable[[Optional[str], Optional[str]], None],
    ):
        """
        Start a download in a background thread.
        format_info: dict from video_info.fetch_video_info formats list.
        """
        self._cancelled = False
        self._current_thread = threading.Thread(
            target=self._download_worker,
            args=(url, format_info, output_dir, progress_callback, completion_callback),
            daemon=True,
        )
        self._current_thread.start()

    def cancel(self):
        """Signal the download to stop."""
        self._cancelled = True

    def _download_worker(
        self,
        url: str,
        format_info: dict,
        output_dir: str,
        progress_callback: Callable[[dict], None],
        completion_callback: Callable[[Optional[str], Optional[str]], None],
    ):
        """Worker function running in a background thread."""
        output_path = None

        def yt_dlp_progress_hook(d):
            if self._cancelled:
                raise Exception("Download cancelled by user.")

            status = d.get("status", "")

            if status == "downloading":
                downloaded = d.get("downloaded_bytes", 0) or 0
                total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
                speed = d.get("speed") or 0
                eta = d.get("eta") or 0

                percent = (downloaded / total * 100) if total > 0 else 0
                speed_str = _format_speed(speed)
                eta_str = _format_eta(eta)
                size_str = _format_bytes(downloaded)

                progress_callback({
                    "status": "downloading",
                    "percent": percent,
                    "speed": speed_str,
                    "eta": eta_str,
                    "downloaded": size_str,
                })

            elif status == "finished":
                progress_callback({
                    "status": "processing",
                    "percent": 99.0,
                    "speed": "",
                    "eta": "",
                    "downloaded": "",
                })

        try:
            # Build output template
            output_template = os.path.join(output_dir, "%(title)s.%(ext)s")

            fmt_type = format_info.get("type", "video")
            format_id = format_info.get("format_id", "bestvideo+bestaudio")

            if fmt_type == "audio":
                # Download audio and convert to mp3
                ydl_opts = {
                    "format": "bestaudio/best",
                    "outtmpl": output_template,
                    "progress_hooks": [yt_dlp_progress_hook],
                    "quiet": True,
                    "no_warnings": True,
                    "postprocessors": [{
                        "key": "FFmpegExtractAudio",
                        "preferredcodec": "mp3",
                        "preferredquality": "192",
                    }],
                }
            else:
                # Download video+audio and merge to mp4
                ydl_opts = {
                    # Use selected video format + best audio, merge to mp4
                    "format": f"{format_id}+bestaudio/best",
                    "outtmpl": output_template,
                    "progress_hooks": [yt_dlp_progress_hook],
                    "quiet": True,
                    "no_warnings": True,
                    "merge_output_format": "mp4",
                    "postprocessors": [{
                        "key": "FFmpegVideoConvertor",
                        "preferedformat": "mp4",
                    }],
                }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                # Try to get the actual filename
                if info:
                    prepared = ydl.prepare_filename(info)
                    # yt-dlp changes extension after merge
                    base = os.path.splitext(prepared)[0]
                    if fmt_type == "audio":
                        candidate = base + ".mp3"
                    else:
                        candidate = base + ".mp4"

                    if os.path.exists(candidate):
                        output_path = candidate
                    else:
                        # Fallback: find newest file in directory
                        output_path = _find_newest_file(output_dir)

            if not self._cancelled:
                completion_callback(output_path, None)

        except Exception as exc:
            if self._cancelled:
                completion_callback(None, "Download cancelled.")
            else:
                completion_callback(None, str(exc))


def _find_newest_file(directory: str) -> Optional[str]:
    """Find the most recently modified file in a directory."""
    try:
        files = [
            os.path.join(directory, f)
            for f in os.listdir(directory)
            if os.path.isfile(os.path.join(directory, f))
        ]
        if not files:
            return None
        return max(files, key=os.path.getmtime)
    except Exception:
        return None


def _format_speed(speed: float) -> str:
    if not speed:
        return "-- KB/s"
    if speed >= 1024 * 1024:
        return f"{speed / (1024*1024):.1f} MB/s"
    return f"{speed / 1024:.0f} KB/s"


def _format_eta(eta: int) -> str:
    if not eta:
        return "--"
    m = eta // 60
    s = eta % 60
    if m > 0:
        return f"{m}m {s}s"
    return f"{s}s"


def _format_bytes(b: int) -> str:
    if not b:
        return "0 B"
    if b >= 1024 * 1024 * 1024:
        return f"{b / (1024**3):.2f} GB"
    if b >= 1024 * 1024:
        return f"{b / (1024**2):.1f} MB"
    return f"{b / 1024:.0f} KB"
