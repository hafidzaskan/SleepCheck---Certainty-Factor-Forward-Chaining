"""Palet warna, tipografi, spasi, dan helper skala tampilan."""

import sys

# ---- Warna ------------------------------------------------------------------
BG = "#F3F5F9"
CARD = "#FFFFFF"
SOFT = "#E8EEF7"
SOFT_HOVER = "#D9E3F2"
LINE = "#DCE3EE"
ACCENT = "#2F6BB0"
ACCENT_HOVER = "#255A97"
ACCENT_DARK = "#1B4478"
TEXT = "#18212E"
MUTED = "#5A6577"
ON_ACCENT = "#FFFFFF"
DANGER = "#C62828"
WARN = "#B85400"
INFO = "#1565C0"
NEUTRAL = "#5F6B7A"

DISABLED_BG = "#E3E7EE"
DISABLED_FG = "#8A94A3"
FOCUS = "#1B4478"

HERO_TEXT = "#D6E2F2"
NOTE_TEXT = "#7A4A12"
NOTE_LINE = "#F3D9B0"

LEVEL_COLORS = {
    "TINGGI": DANGER,
    "SEDANG": WARN,
    "RENDAH": INFO,
    "TIDAK_DIKETAHUI": NEUTRAL,
    "TIDAK_ADA": NEUTRAL,
}

LEVEL_SOFT = {
    "TINGGI": "#FDECEA",
    "SEDANG": "#FFF4E5",
    "RENDAH": "#E9F1FB",
    "TIDAK_DIKETAHUI": "#EEF1F5",
    "TIDAK_ADA": "#EEF1F5",
}

# ---- Tipografi --------------------------------------------------------------
if sys.platform == "win32":
    FAMILY = "Segoe UI"
    MONO = "Consolas"
elif sys.platform == "darwin":
    FAMILY = "Helvetica Neue"
    MONO = "Menlo"
else:
    FAMILY = "DejaVu Sans"
    MONO = "DejaVu Sans Mono"


def font(size: int = 11, weight: str = "normal", family: str = None):
    """Tuple font Tk. `weight` boleh berisi 'bold', 'underline', atau gabungannya."""
    return (family or FAMILY, size, weight)


# ---- Tata letak -------------------------------------------------------------
# Lebar maksimum konten (piksel logis). Di jendela yang lebih lebar, konten
# dipusatkan agar baris teks tetap nyaman dibaca.
CONTENT_MAX = 960

_scale = 1.0


def init_scaling(root) -> float:
    """Baca faktor skala layar Windows (100%, 125%, 150%, ...) dari root Tk."""
    global _scale
    try:
        _scale = max(1.0, float(root.winfo_fpixels("1i")) / 96.0)
    except Exception:
        _scale = 1.0
    return _scale


def px(value: float) -> int:
    """Ubah ukuran logis (piksel pada 100%) menjadi piksel sesuai skala layar."""
    return int(round(value * _scale))


def shade(color: str, factor: float) -> str:
    """Gelapkan (factor < 0) atau terangkan (factor > 0) warna hex #RRGGBB."""
    color = color.lstrip("#")
    r, g, b = (int(color[i:i + 2], 16) for i in (0, 2, 4))
    if factor < 0:
        r, g, b = (int(c * (1 + factor)) for c in (r, g, b))
    else:
        r, g, b = (int(c + (255 - c) * factor) for c in (r, g, b))
    return f"#{r:02X}{g:02X}{b:02X}"
