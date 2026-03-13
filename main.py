"""
main.py
YouTube Downloader – Main Flet Application
Targets Flet 0.25.x stable. Dark-mode, professional UI.
"""

import os
import threading
from pathlib import Path

import flet as ft

import ui_components as ui
from downloader import DownloadManager
from file_manager import (
    add_to_library,
    delete_file,
    get_file_size,
    load_library,
)
from video_info import fetch_video_info


# ── App state defaults ───────────────────────────────────────────────────────
DEFAULT_DOWNLOAD_DIR = str(Path.home() / "Downloads" / "YTDownloader")


def main(page: ft.Page):
    # ── Page / window setup ─────────────────────────────────────────────────
    page.title = "YouTube Downloader"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = ui.BG_DARK
    page.padding = 0
    page.window.width = 1000
    page.window.height = 780
    page.window.min_width = 720
    page.window.min_height = 600
    page.window.title_bar_hidden = False
    page.fonts = {}
    page.theme = ft.Theme(
        color_scheme_seed=ui.ACCENT,
        use_material3=True,
    )

    # ── App state ────────────────────────────────────────────────────────────
    download_dir = DEFAULT_DOWNLOAD_DIR
    video_info: dict = {}
    selected_format: dict = {}
    download_manager = DownloadManager()
    is_downloading = False

    os.makedirs(download_dir, exist_ok=True)

    # ── Controls – URL input ─────────────────────────────────────────────────
    url_field = ui.text_field(
        hint="Paste YouTube URL here…",
        expand=True,
        on_submit=lambda e: fetch_info_clicked(e),
    )
    fetch_btn = ui.accent_button(
        "Fetch Info", ft.Icons.SEARCH, on_click=lambda e: fetch_info_clicked(e)
    )
    fetch_loading = ft.ProgressRing(
        width=20, height=20, stroke_width=2,
        color=ui.ACCENT, visible=False
    )

    # ── Controls – Video preview ─────────────────────────────────────────────
    thumb_img = ft.Image(
        src="",
        width=240,
        height=135,
        fit=ft.ImageFit.COVER,
        border_radius=8,
        visible=False,
    )
    thumb_placeholder = ft.Container(
        width=240,
        height=135,
        bgcolor="#111111",
        border_radius=8,
        content=ft.Column(
            controls=[
                ft.Icon(ft.Icons.PLAY_CIRCLE_OUTLINE, size=40, color=ui.TEXT_MUTED),
                ft.Text("No video", color=ui.TEXT_MUTED, size=12),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        visible=True,
    )
    video_title_text = ft.Text(
        "No video loaded", size=15, weight=ft.FontWeight.W_600, color=ui.TEXT_PRIMARY
    )
    video_duration_text = ft.Text("", size=13, color=ui.TEXT_SEC)
    video_uploader_text = ft.Text("", size=12, color=ui.TEXT_MUTED)

    # ── Controls – Format selection ──────────────────────────────────────────
    format_dropdown = ft.Dropdown(
        label="Select quality",
        label_style=ft.TextStyle(color=ui.TEXT_MUTED),
        text_style=ft.TextStyle(color=ui.TEXT_PRIMARY),
        bgcolor=ui.INPUT_BG,
        border_color=ui.CARD_BORDER,
        focused_border_color=ui.ACCENT,
        border_radius=8,
        options=[],
        disabled=True,
        expand=True,
        on_change=lambda e: on_format_selected(e),
    )

    # ── Controls – Download location ─────────────────────────────────────────
    dir_text = ft.Text(
        download_dir,
        size=12,
        color=ui.TEXT_SEC,
        overflow=ft.TextOverflow.ELLIPSIS,
        expand=True,
    )
    file_picker = ft.FilePicker(on_result=lambda e: on_dir_picked(e))
    page.overlay.append(file_picker)

    # ── Controls – Progress ──────────────────────────────────────────────────
    progress_bar = ft.ProgressBar(
        value=0,
        bgcolor="#2A2A2A",
        color=ui.ACCENT,
        height=6,
        border_radius=3,
    )
    percent_text = ft.Text("0%", size=12, color=ui.TEXT_SEC)
    speed_text = ft.Text("", size=12, color=ui.TEXT_SEC)
    eta_text = ft.Text("", size=12, color=ui.TEXT_SEC)
    status_text = ft.Text("", size=13, color=ui.TEXT_SEC)
    progress_container = ft.Container(
        content=ui.progress_section(progress_bar, percent_text, speed_text, eta_text),
        visible=False,
    )

    # ── Controls – Download button ───────────────────────────────────────────
    download_btn = ui.accent_button(
        "Download",
        ft.Icons.DOWNLOAD,
        on_click=lambda e: start_download(e),
        disabled=True,
        width=180,
    )
    cancel_btn = ui.ghost_button(
        "Cancel",
        ft.Icons.CANCEL_OUTLINED,
        on_click=lambda e: cancel_download(e),
        text_color=ui.ERROR_COLOR,
    )
    cancel_btn.visible = False

    # ── Controls – Library ───────────────────────────────────────────────────
    library_list = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO)

    # ── Snackbar helper ──────────────────────────────────────────────────────
    def show_snack(message: str, color: str = ui.SUCCESS):
        page.snack_bar = ft.SnackBar(
            content=ft.Text(message, color=ft.Colors.WHITE),
            bgcolor=color,
            duration=3000,
        )
        page.snack_bar.open = True
        page.update()

    # ── Event: Fetch Info ────────────────────────────────────────────────────
    def fetch_info_clicked(e):
        nonlocal video_info, selected_format
        url = url_field.value.strip() if url_field.value else ""

        if not url:
            show_snack("Please paste a YouTube URL first.", ui.WARNING)
            return

        # Show loading state
        fetch_btn.disabled = True
        fetch_loading.visible = True
        thumb_placeholder.visible = True
        thumb_img.visible = False
        video_title_text.value = "Fetching info…"
        video_duration_text.value = ""
        video_uploader_text.value = ""
        format_dropdown.options = []
        format_dropdown.value = None
        format_dropdown.disabled = True
        download_btn.disabled = True
        selected_format = {}
        page.update()

        def worker():
            nonlocal video_info, selected_format
            try:
                info = fetch_video_info(url)
                video_info = info

                def apply_ui():
                    video_title_text.value = info["title"]
                    video_duration_text.value = f"Duration: {info['duration']}"
                    video_uploader_text.value = f"By {info['uploader']}"

                    # Set thumbnail
                    if info.get("thumbnail"):
                        thumb_img.src = info["thumbnail"]
                        thumb_img.visible = True
                        thumb_placeholder.visible = False
                    else:
                        thumb_img.visible = False
                        thumb_placeholder.visible = True

                    # Populate format dropdown
                    format_dropdown.options = [
                        ft.dropdown.Option(
                            key=str(i),
                            text=fmt["label"],
                        )
                        for i, fmt in enumerate(info["formats"])
                    ]
                    format_dropdown.disabled = False

                    fetch_btn.disabled = False
                    fetch_loading.visible = False
                    page.update()

                page.run_thread(apply_ui)

            except Exception as exc:
                def show_err():
                    video_title_text.value = "Failed to fetch video info."
                    video_duration_text.value = str(exc)
                    fetch_btn.disabled = False
                    fetch_loading.visible = False
                    show_snack(f"Error: {exc}", ui.ERROR_COLOR)
                    page.update()
                page.run_thread(show_err)

        threading.Thread(target=worker, daemon=True).start()

    # ── Event: Format selected ───────────────────────────────────────────────
    def on_format_selected(e):
        nonlocal selected_format
        if e.control.value is not None and video_info.get("formats"):
            idx = int(e.control.value)
            selected_format = video_info["formats"][idx]
            download_btn.disabled = False
        else:
            selected_format = {}
            download_btn.disabled = True
        page.update()

    # ── Event: Pick directory ─────────────────────────────────────────────────
    def on_dir_picked(e: ft.FilePickerResultEvent):
        nonlocal download_dir
        if e.path:
            download_dir = e.path
            os.makedirs(download_dir, exist_ok=True)
            dir_text.value = download_dir
            page.update()

    # ── Event: Start download ────────────────────────────────────────────────
    def start_download(e):
        nonlocal is_downloading
        if not video_info or not selected_format:
            show_snack("Select a video and format first.", ui.WARNING)
            return
        if is_downloading:
            return

        is_downloading = True
        download_btn.disabled = True
        cancel_btn.visible = True
        progress_container.visible = True
        progress_bar.value = 0
        percent_text.value = "0%"
        speed_text.value = ""
        eta_text.value = ""
        status_text.value = ""
        page.update()

        url = url_field.value.strip()

        def on_progress(info: dict):
            def apply():
                pct = info.get("percent", 0) / 100
                progress_bar.value = pct
                percent_text.value = f"{info.get('percent', 0):.1f}%"
                speed_text.value = info.get("speed", "")
                eta_text.value = info.get("eta", "")
                if info.get("status") == "processing":
                    percent_text.value = "Processing…"
                page.update()
            page.run_thread(apply)

        def on_complete(filepath, error):
            nonlocal is_downloading
            is_downloading = False

            def apply():
                download_btn.disabled = False
                cancel_btn.visible = False

                if error:
                    progress_container.visible = False
                    show_snack(f"Download failed: {error}", ui.ERROR_COLOR)
                else:
                    progress_bar.value = 1.0
                    percent_text.value = "100% – Complete!"
                    show_snack("Download complete!", ui.SUCCESS)

                    # Save to library
                    if filepath and os.path.exists(filepath):
                        entry = {
                            "filepath": filepath,
                            "filename": os.path.basename(filepath),
                            "title": video_info.get("title", "Unknown"),
                            "resolution": selected_format.get("resolution", ""),
                            "filesize": get_file_size(filepath),
                            "thumbnail": video_info.get("thumbnail", ""),
                        }
                        add_to_library(download_dir, entry)
                        refresh_library()

                page.update()

            page.run_thread(apply)

        download_manager.download(
            url=url,
            format_info=selected_format,
            output_dir=download_dir,
            progress_callback=on_progress,
            completion_callback=on_complete,
        )

    # ── Event: Cancel download ───────────────────────────────────────────────
    def cancel_download(e):
        download_manager.cancel()

    # ── Library helpers ──────────────────────────────────────────────────────
    def build_library_item(item: dict) -> ft.Control:
        filepath = item.get("filepath", "")
        filename = item.get("filename", "Unknown")
        title = item.get("title", filename)
        resolution = item.get("resolution", "")
        filesize = item.get("filesize", "")
        thumbnail = item.get("thumbnail", "")

        # Thumbnail or placeholder
        if thumbnail:
            thumb = ft.Image(
                src=thumbnail,
                width=120,
                height=68,
                fit=ft.ImageFit.COVER,
                border_radius=6,
            )
        else:
            thumb = ft.Container(
                width=120,
                height=68,
                bgcolor="#111111",
                border_radius=6,
                content=ft.Icon(ft.Icons.MOVIE, color=ui.TEXT_MUTED, size=28),
                alignment=ft.alignment.center,
            )

        # Resolution badge colour
        badge_color = (
            ui.ACCENT if "1080" in resolution or "720" in resolution
            else ui.SUCCESS if "Audio" in resolution
            else ui.WARNING
        )

        def open_file(_):
            import subprocess, sys
            try:
                if sys.platform == "win32":
                    os.startfile(filepath)
                elif sys.platform == "darwin":
                    subprocess.Popen(["open", filepath])
                else:
                    subprocess.Popen(["xdg-open", filepath])
            except Exception as ex:
                show_snack(f"Cannot open file: {ex}", ui.ERROR_COLOR)

        def delete_item(_):
            success, err = delete_file(filepath)
            if success:
                refresh_library()
                show_snack("File deleted.", ui.WARNING)
            else:
                show_snack(f"Delete failed: {err}", ui.ERROR_COLOR)

        return ui.card(
            ft.Row(
                controls=[
                    thumb,
                    ft.Column(
                        controls=[
                            ft.Text(
                                title,
                                size=13,
                                weight=ft.FontWeight.W_600,
                                color=ui.TEXT_PRIMARY,
                                max_lines=2,
                                overflow=ft.TextOverflow.ELLIPSIS,
                            ),
                            ft.Row(
                                controls=[
                                    ui.status_badge(resolution or "?", badge_color),
                                    ft.Text(filesize, size=12, color=ui.TEXT_MUTED),
                                ],
                                spacing=8,
                            ),
                            ft.Text(
                                filepath,
                                size=10,
                                color=ui.TEXT_MUTED,
                                overflow=ft.TextOverflow.ELLIPSIS,
                            ),
                            ft.Row(
                                controls=[
                                    ui.ghost_button(
                                        "Open", ft.Icons.OPEN_IN_NEW, on_click=open_file
                                    ),
                                    ui.ghost_button(
                                        "Delete",
                                        ft.Icons.DELETE_OUTLINE,
                                        on_click=delete_item,
                                        icon_color=ui.ERROR_COLOR,
                                        text_color=ui.ERROR_COLOR,
                                    ),
                                ],
                                spacing=8,
                            ),
                        ],
                        spacing=6,
                        expand=True,
                    ),
                ],
                spacing=14,
                vertical_alignment=ft.CrossAxisAlignment.START,
            ),
            padding=14,
            margin=0,
        )

    def refresh_library():
        items = load_library(download_dir)
        library_list.controls.clear()
        if items:
            for item in reversed(items):  # newest first
                library_list.controls.append(build_library_item(item))
        else:
            library_list.controls.append(
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Icon(ft.Icons.INBOX_OUTLINED, size=48, color=ui.TEXT_MUTED),
                            ft.Text("No downloads yet", color=ui.TEXT_MUTED, size=14),
                        ],
                        alignment=ft.MainAxisAlignment.CENTER,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=8,
                    ),
                    alignment=ft.alignment.center,
                    padding=40,
                )
            )
        page.update()

    # Initial library load
    refresh_library()

    # ── Build Layout ─────────────────────────────────────────────────────────

    # TOP BAR
    top_bar = ft.Container(
        content=ft.Row(
            controls=[
                ft.Row(
                    controls=[
                        ft.Container(
                            content=ft.Icon(ft.Icons.PLAY_CIRCLE, color=ui.ACCENT, size=28),
                            margin=ft.margin.only(right=8),
                        ),
                        ft.Text(
                            "YouTube Downloader",
                            size=18,
                            weight=ft.FontWeight.W_700,
                            color=ui.TEXT_PRIMARY,
                        ),
                    ],
                ),
                ft.Text("v1.0  •  Powered by yt-dlp", size=11, color=ui.TEXT_MUTED),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        ),
        bgcolor="#0A0A0A",
        padding=ft.padding.symmetric(horizontal=24, vertical=14),
        border=ft.border.only(bottom=ft.BorderSide(1, ui.CARD_BORDER)),
    )

    # URL INPUT SECTION
    url_section = ui.card(
        ft.Column(
            controls=[
                ui.section_title("Video URL"),
                ft.Row(
                    controls=[
                        url_field,
                        fetch_loading,
                        fetch_btn,
                    ],
                    spacing=10,
                ),
            ],
            spacing=12,
        ),
        margin=ft.margin.only(bottom=12),
    )

    # VIDEO PREVIEW SECTION
    preview_section = ui.card(
        ft.Row(
            controls=[
                ft.Stack(
                    controls=[thumb_placeholder, thumb_img],
                    width=240,
                    height=135,
                ),
                ft.Column(
                    controls=[
                        video_title_text,
                        video_duration_text,
                        video_uploader_text,
                        ft.Container(height=4),
                        ft.Row(
                            controls=[
                                format_dropdown,
                            ],
                        ),
                    ],
                    spacing=6,
                    expand=True,
                ),
            ],
            spacing=16,
            vertical_alignment=ft.CrossAxisAlignment.START,
        ),
        margin=ft.margin.only(bottom=12),
    )

    # DOWNLOAD CONTROLS SECTION
    download_section = ui.card(
        ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.FOLDER_OUTLINED, color=ui.TEXT_MUTED, size=18),
                        ft.Text("Download location:", size=13, color=ui.TEXT_SEC),
                        dir_text,
                        ui.ghost_button(
                            "Browse",
                            ft.Icons.FOLDER_OPEN,
                            on_click=lambda e: file_picker.get_directory_path(
                                dialog_title="Select download folder"
                            ),
                        ),
                    ],
                    spacing=8,
                ),
                ui.divider(),
                ft.Row(
                    controls=[
                        download_btn,
                        cancel_btn,
                        ft.Container(expand=True),
                        status_text,
                    ],
                    spacing=10,
                ),
                progress_container,
            ],
            spacing=14,
        ),
        margin=ft.margin.only(bottom=12),
    )

    # LIBRARY SECTION
    library_section = ft.Column(
        controls=[
            ft.Row(
                controls=[
                    ui.section_title("Downloaded Videos"),
                    ft.Container(expand=True),
                    ui.ghost_button(
                        "Refresh",
                        ft.Icons.REFRESH,
                        on_click=lambda e: refresh_library(),
                    ),
                ],
            ),
            library_list,
        ],
        spacing=12,
    )

    # MAIN SCROLLABLE CONTENT
    main_content = ft.Column(
        controls=[
            url_section,
            preview_section,
            download_section,
            library_section,
        ],
        spacing=0,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )

    # ROOT LAYOUT
    page.add(
        ft.Column(
            controls=[
                top_bar,
                ft.Container(
                    content=main_content,
                    padding=ft.padding.all(20),
                    expand=True,
                ),
            ],
            spacing=0,
            expand=True,
        )
    )

    page.update()


# ── Entry point ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    ft.app(target=main)
