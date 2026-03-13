"""
video_info.py
Fetches video metadata (title, thumbnail, duration, formats) from YouTube using yt-dlp.
"""

import yt_dlp


def format_duration(seconds: int) -> str:
    """Convert seconds to human-readable duration string."""
    if not seconds:
        return "Unknown"
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    if h > 0:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"


def format_filesize(bytes_val) -> str:
    """Convert bytes to human-readable file size."""
    if not bytes_val:
        return "~Unknown"
    mb = bytes_val / (1024 * 1024)
    if mb >= 1024:
        return f"~{mb/1024:.1f} GB"
    return f"~{mb:.0f} MB"


def fetch_video_info(url: str) -> dict:
    """
    Fetch video metadata from a YouTube URL.
    Returns a dict with title, thumbnail, duration, formats list.
    Raises an exception on error.
    """
    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)

    if not info:
        raise ValueError("Could not retrieve video information.")

    # Build a clean list of useful formats
    formats = _extract_formats(info.get("formats", []))

    return {
        "id": info.get("id", ""),
        "title": info.get("title", "Unknown Title"),
        "thumbnail": info.get("thumbnail", ""),
        "duration": format_duration(info.get("duration", 0)),
        "duration_seconds": info.get("duration", 0),
        "uploader": info.get("uploader", "Unknown"),
        "view_count": info.get("view_count", 0),
        "formats": formats,
    }


def _extract_formats(raw_formats: list) -> list:
    """
    Parse and deduplicate yt-dlp format list into user-friendly options.
    Returns sorted list of format dicts.
    """
    seen_resolutions = set()
    clean_formats = []

    # Add audio-only option first
    # Find best audio format
    best_audio = None
    for f in raw_formats:
        if f.get("acodec") != "none" and f.get("vcodec") == "none":
            if best_audio is None or (f.get("abr") or 0) > (best_audio.get("abr") or 0):
                best_audio = f

    if best_audio:
        clean_formats.append({
            "format_id": best_audio["format_id"],
            "label": "Audio Only – MP3",
            "resolution": "audio",
            "ext": "mp3",
            "filesize": format_filesize(best_audio.get("filesize") or best_audio.get("filesize_approx")),
            "type": "audio",
        })

    # Video formats - prefer mp4, pick best per resolution
    resolution_map = {}
    for f in raw_formats:
        height = f.get("height")
        if not height:
            continue
        vcodec = f.get("vcodec", "none")
        if vcodec == "none":
            continue

        key = height
        ext = f.get("ext", "mp4")
        # Prefer mp4 formats
        existing = resolution_map.get(key)
        if existing is None:
            resolution_map[key] = f
        elif ext == "mp4" and existing.get("ext") != "mp4":
            resolution_map[key] = f
        elif (f.get("filesize") or 0) > (existing.get("filesize") or 0) and ext == existing.get("ext"):
            resolution_map[key] = f

    # Sort by resolution descending
    for height in sorted(resolution_map.keys(), reverse=True):
        f = resolution_map[height]
        ext = f.get("ext", "mp4")
        size = format_filesize(f.get("filesize") or f.get("filesize_approx"))
        label = f"{height}p {ext.upper()} – {size}"
        clean_formats.append({
            "format_id": f["format_id"],
            "label": label,
            "resolution": f"{height}p",
            "ext": ext,
            "filesize": size,
            "height": height,
            "type": "video",
        })

    return clean_formats
