"""Shared console color helpers for 6GPE scripts.

Truecolor / VT helpers used by the menu and password generator.
"""
from __future__ import annotations

import os


def ensure_ansi() -> None:
    """Enable VT processing on Windows consoles so colorama truecolor works."""
    if os.name != "nt":
        return
    try:
        import ctypes
        k = ctypes.windll.kernel32
        h = k.GetStdHandle(-11)
        mode = ctypes.c_uint32()
        if k.GetConsoleMode(h, ctypes.byref(mode)):
            k.SetConsoleMode(h, mode.value | 0x0004)
    except Exception:
        pass


def rgb_to_ansi(r: int, g: int, b: int) -> str:
    return f"\x1b[38;2;{r & 255};{g & 255};{b & 255}m"


def reset_ansi() -> str:
    return "\x1b[0m"


def blend_rgb(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return (
        int(a[0] + (b[0] - a[0]) * t) & 255,
        int(a[1] + (b[1] - a[1]) * t) & 255,
        int(a[2] + (b[2] - a[2]) * t) & 255,
    )


def gamma_correct(c: int, gamma: float = 2.2) -> int:
    if c <= 0:
        return 0
    if c >= 255:
        return 255
    return int(round(255 * ((c / 255.0) ** (1.0 / gamma)))) & 255


ensure_ansi()
