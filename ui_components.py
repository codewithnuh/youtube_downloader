"""
ui_components.py
Reusable UI components and styling helpers for the YouTube Downloader app.
Targets Flet 0.25.x stable API.
"""

import flet as ft


# ── Colour palette ──────────────────────────────────────────────────────────
BG_DARK      = "#0F0F0F"   # Main background
CARD_BG      = "#1A1A1A"   # Card / panel background
CARD_BORDER  = "#2A2A2A"   # Card border
ACCENT       = "#FF0000"   # YouTube red accent
ACCENT_HOVER = "#CC0000"
SUCCESS      = "#22C55E"
WARNING      = "#F59E0B"
ERROR_COLOR  = "#EF4444"
TEXT_PRIMARY = "#FFFFFF"
TEXT_SEC     = "#9CA3AF"
TEXT_MUTED   = "#6B7280"
INPUT_BG     = "#111111"


def card(content: ft.Control, padding: int = 20, margin: int = 0) -> ft.Container:
    """A dark rounded card container."""
    return ft.Container(
        content=content,
        bgcolor=CARD_BG,
        border_radius=12,
        border=ft.border.all(1, CARD_BORDER),
        padding=padding,
        margin=margin,
    )


def section_title(text: str) -> ft.Text:
    return ft.Text(
        text,
        size=16,
        weight=ft.FontWeight.W_600,
        color=TEXT_PRIMARY,
    )


def muted_text(text: str, size: int = 12) -> ft.Text:
    return ft.Text(text, size=size, color=TEXT_MUTED)


def accent_button(
    label: str,
    icon: str,
    on_click=None,
    disabled: bool = False,
    width: int = None,
) -> ft.ElevatedButton:
    """Red accent primary button."""
    return ft.ElevatedButton(
        text=label,
        icon=icon,
        on_click=on_click,
        disabled=disabled,
        width=width,
        style=ft.ButtonStyle(
            bgcolor={
                ft.ControlState.DEFAULT: ACCENT,
                ft.ControlState.DISABLED: "#3A1A1A",
                ft.ControlState.HOVERED: ACCENT_HOVER,
            },
            color={
                ft.ControlState.DEFAULT: TEXT_PRIMARY,
                ft.ControlState.DISABLED: TEXT_MUTED,
            },
            shape=ft.RoundedRectangleBorder(radius=8),
            padding=ft.padding.symmetric(horizontal=20, vertical=12),
        ),
    )


def ghost_button(
    label: str,
    icon: str,
    on_click=None,
    icon_color: str = TEXT_SEC,
    text_color: str = TEXT_SEC,
) -> ft.ElevatedButton:
    """Subtle secondary button."""
    return ft.ElevatedButton(
        text=label,
        icon=icon,
        icon_color=icon_color,
        on_click=on_click,
        style=ft.ButtonStyle(
            bgcolor={
                ft.ControlState.DEFAULT: "#222222",
                ft.ControlState.HOVERED: "#2D2D2D",
            },
            color={ft.ControlState.DEFAULT: text_color},
            shape=ft.RoundedRectangleBorder(radius=8),
            side=ft.BorderSide(1, CARD_BORDER),
            padding=ft.padding.symmetric(horizontal=16, vertical=10),
        ),
    )


def status_badge(label: str, color: str) -> ft.Container:
    return ft.Container(
        content=ft.Text(label, size=11, color=color, weight=ft.FontWeight.W_600),
        bgcolor=f"{color}22",
        border_radius=20,
        padding=ft.padding.symmetric(horizontal=10, vertical=4),
        border=ft.border.all(1, f"{color}55"),
    )


def divider() -> ft.Divider:
    return ft.Divider(height=1, color=CARD_BORDER)


def text_field(
    hint: str,
    value: str = "",
    on_change=None,
    on_submit=None,
    expand: bool = True,
    suffix=None,
) -> ft.TextField:
    return ft.TextField(
        value=value,
        hint_text=hint,
        hint_style=ft.TextStyle(color=TEXT_MUTED),
        text_style=ft.TextStyle(color=TEXT_PRIMARY, size=14),
        bgcolor=INPUT_BG,
        border_color=CARD_BORDER,
        focused_border_color=ACCENT,
        border_radius=8,
        content_padding=ft.padding.symmetric(horizontal=16, vertical=14),
        expand=expand,
        on_change=on_change,
        on_submit=on_submit,
        suffix=suffix,
        cursor_color=ACCENT,
    )


def progress_section(
    progress_bar: ft.ProgressBar,
    percent_text: ft.Text,
    speed_text: ft.Text,
    eta_text: ft.Text,
) -> ft.Control:
    """Builds the download progress display widget."""
    return ft.Column(
        controls=[
            ft.Row(
                controls=[
                    ft.Text("Downloading...", color=TEXT_SEC, size=13),
                    ft.Row(
                        controls=[
                            speed_text,
                            ft.Text("•", color=TEXT_MUTED, size=13),
                            ft.Text("ETA:", color=TEXT_MUTED, size=12),
                            eta_text,
                        ],
                        spacing=6,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            progress_bar,
            ft.Row(
                controls=[percent_text],
                alignment=ft.MainAxisAlignment.END,
            ),
        ],
        spacing=8,
    )


def info_chip(icon: str, label: str, value: str) -> ft.Row:
    return ft.Row(
        controls=[
            ft.Icon(icon, size=14, color=ACCENT),
            ft.Text(f"{label}:", size=12, color=TEXT_MUTED),
            ft.Text(value, size=12, color=TEXT_PRIMARY, weight=ft.FontWeight.W_500),
        ],
        spacing=4,
    )
