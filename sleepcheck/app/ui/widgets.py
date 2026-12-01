"""Widget dasar yang dipakai ulang oleh semua layar."""

import sys
import tkinter as tk
from tkinter import ttk

from ..domain.models import SCALE
from . import theme as T


class Screen(tk.Frame):
    """Basis semua layar. Subkelas mengimplementasikan build()."""

    def __init__(self, parent, app, **kwargs):
        super().__init__(parent, bg=T.BG)
        self.app = app
        self.build(**kwargs)

    def build(self, **kwargs):
        raise NotImplementedError


# ---- Teks -------------------------------------------------------------------
def _auto_wrap(widget, container, margin, padx):
    """Sesuaikan wraplength label dengan lebar kontainer setiap kali berubah."""
    widget.configure(wraplength=T.px(600))

    def fit(_event=None):
        try:
            width = container.winfo_width()
            if width < 60:
                return
            target = max(width - margin - 2 * padx - 4, T.px(80))
            if abs(target - int(float(widget.cget("wraplength")))) >= 2:
                widget.configure(wraplength=target)
        except tk.TclError:
            pass

    container.bind("<Configure>", fit, add="+")
    widget.after_idle(fit)


def label(parent, text, size=11, weight="normal", color=T.TEXT, bg=T.CARD,
          wrap=False, wrap_margin=0, mono=False, **kwargs):
    """Label teks.

    wrap=True membungkus teks mengikuti lebar `parent` (dikurangi `wrap_margin`
    bila ada widget lain di baris yang sama). Argumen lama `wraplength=` tetap
    diterima dan diperlakukan sebagai wrap=True.
    """
    kwargs.setdefault("anchor", "w")
    kwargs.setdefault("justify", "left")
    if kwargs.pop("wraplength", None):
        wrap = True
    # Label hanya menerima padding tunggal; tuple (atas, bawah) dirapikan di sini.
    pady = kwargs.pop("pady", 0)
    padx = kwargs.pop("padx", 0)
    kwargs["pady"] = pady[0] if isinstance(pady, (tuple, list)) else pady
    kwargs["padx"] = padx[0] if isinstance(padx, (tuple, list)) else padx
    widget = tk.Label(
        parent, text=text,
        font=T.font(size, weight, T.MONO if mono else None),
        fg=color, bg=bg, **kwargs,
    )
    if wrap:
        _auto_wrap(widget, parent, wrap_margin, int(kwargs["padx"]))
    return widget


# ---- Kartu & pembatas -------------------------------------------------------
def card(parent, bg=T.CARD):
    return tk.Frame(parent, bg=bg, highlightbackground=T.LINE, highlightthickness=1, bd=0)


def panel(parent, padx=22, pady=18, bg=T.CARD, border=T.LINE):
    """Kartu berpadding. Mengembalikan (outer, body); pack `outer`, isi `body`."""
    outer = tk.Frame(parent, bg=bg, highlightbackground=border, highlightcolor=border,
                     highlightthickness=1, bd=0)
    body = tk.Frame(outer, bg=bg)
    body.pack(fill="both", expand=True, padx=T.px(padx), pady=T.px(pady))
    return outer, body


def divider(parent, bg=T.LINE):
    return tk.Frame(parent, bg=bg, height=1)


# ---- Tombol -----------------------------------------------------------------
class HoverButton(tk.Button):
    """Tombol flat dengan state hover, fokus keyboard, dan disabled."""

    def __init__(self, parent, text, command, *, bg, fg, hover_bg, font, padx, pady,
                 hover_fg=None):
        self._bg, self._fg = bg, fg
        self._hover_bg = hover_bg
        self._hover_fg = hover_fg or fg
        self._font = font
        self._hovered = False
        self._enabled = True
        super().__init__(
            parent, text=text, command=command, relief="flat", bd=0, cursor="hand2",
            padx=padx, pady=pady, takefocus=True, highlightthickness=2,
            highlightcolor=T.FOCUS, disabledforeground=T.DISABLED_FG,
        )
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Return>", lambda _e: self.invoke())
        self.bind("<KP_Enter>", lambda _e: self.invoke())
        self._apply()

    def _apply(self):
        if not self._enabled:
            bg, fg = T.DISABLED_BG, T.DISABLED_FG
        elif self._hovered:
            bg, fg = self._hover_bg, self._hover_fg
        else:
            bg, fg = self._bg, self._fg
        try:
            self.configure(
                bg=bg, fg=fg, font=self._font, highlightbackground=bg,
                activebackground=T.shade(self._hover_bg, -0.06),
                activeforeground=self._hover_fg,
                state="normal" if self._enabled else "disabled",
                cursor="hand2" if self._enabled else "arrow",
            )
        except tk.TclError:
            pass  # widget sudah dihancurkan saat layar berpindah

    def _on_enter(self, _event):
        self._hovered = True
        self._apply()

    def _on_leave(self, _event):
        self._hovered = False
        self._apply()

    def restyle(self, bg=None, fg=None, hover_bg=None, hover_fg=None, font=None):
        if bg is not None:
            self._bg = bg
        if fg is not None:
            self._fg = fg
            self._hover_fg = hover_fg or fg
        if hover_bg is not None:
            self._hover_bg = hover_bg
        if font is not None:
            self._font = font
        self._apply()

    def set_enabled(self, enabled: bool):
        self._enabled = bool(enabled)
        self._hovered = self._hovered and self._enabled
        self._apply()


def primary(parent, text, command, bg=T.ACCENT, fg=T.ON_ACCENT):
    return HoverButton(
        parent, text, command, bg=bg, fg=fg, hover_bg=T.shade(bg, -0.14),
        font=T.font(11, "bold"), padx=T.px(22), pady=T.px(9),
    )


def ghost(parent, text, command, fg=T.ACCENT_DARK, bg=T.SOFT):
    return HoverButton(
        parent, text, command, bg=bg, fg=fg, hover_bg=T.shade(bg, -0.07),
        font=T.font(10, "bold"), padx=T.px(16), pady=T.px(8),
    )


def link(parent, text, command, bg=T.BG, fg=T.ACCENT_DARK):
    hover = T.SOFT if bg in (T.CARD, T.BG) else T.shade(bg, -0.06)
    return HoverButton(
        parent, text, command, bg=bg, fg=fg, hover_bg=hover,
        font=T.font(10, "bold"), padx=T.px(10), pady=T.px(5),
    )


# ---- Bar progres ------------------------------------------------------------
def _pill(canvas, x0, y0, x1, y1, fill):
    height = y1 - y0
    x1 = max(x1, x0 + height)
    canvas.create_oval(x0, y0, x0 + height, y1, fill=fill, outline="")
    canvas.create_oval(x1 - height, y0, x1, y1, fill=fill, outline="")
    if x1 - x0 > height:
        radius = height / 2
        canvas.create_rectangle(x0 + radius, y0, x1 - radius, y1, fill=fill, outline="")


class ProgressBar(tk.Canvas):
    def __init__(self, parent, value=0.0, height=8, color=T.ACCENT, bg=T.BG):
        super().__init__(parent, height=T.px(height), bg=bg, highlightthickness=0, bd=0)
        self.value = value
        self.color = color
        self.bind("<Configure>", lambda _e: self.draw())
        self.draw()

    def set(self, value: float):
        self.value = max(0.0, min(1.0, value))
        self.draw()

    def draw(self):
        self.delete("all")
        width = max(self.winfo_width(), 1)
        height = int(self.cget("height"))
        _pill(self, 0, 0, width, height, T.LINE)
        filled = int(width * max(0.0, min(1.0, self.value)))
        if filled > 0:
            _pill(self, 0, 0, filled, height, self.color)


class Bar(tk.Canvas):
    """Bar persentase horizontal."""

    def __init__(self, parent, value=0.0, color=T.ACCENT, height=10, bg=T.CARD):
        super().__init__(parent, height=T.px(height), bg=bg, highlightthickness=0, bd=0)
        self.value = value
        self.color = color
        self.bind("<Configure>", lambda _e: self.draw())
        self.draw()

    def draw(self):
        self.delete("all")
        width = max(self.winfo_width(), 1)
        height = int(self.cget("height"))
        _pill(self, 0, 0, width, height, T.SOFT)
        filled = int(width * max(0.0, min(1.0, self.value)))
        if filled > 0:
            _pill(self, 0, 0, filled, height, self.color)


# ---- Pemilih skala ----------------------------------------------------------
class ScaleSelector(tk.Frame):
    """Pemilih skala 6 tingkat: 3 kolom x 2 baris, otomatis 2 kolom x 3 baris
    bila ruangnya sempit."""

    def __init__(self, parent, value=None, on_change=None):
        super().__init__(parent, bg=T.CARD)
        self.value = value
        self.on_change = on_change
        self._cols = 0
        self._buttons = []
        for text, numeric in SCALE:
            button = HoverButton(
                self, text, lambda v=numeric: self.select(v),
                bg=T.SOFT, fg=T.TEXT, hover_bg=T.SOFT_HOVER,
                font=T.font(10), padx=T.px(6), pady=T.px(8),
            )
            self._buttons.append((numeric, button))
        self._layout(3)
        self.bind("<Configure>", self._on_resize)
        self.refresh()

    def _on_resize(self, event):
        self._layout(3 if event.width >= T.px(480) else 2)

    def _layout(self, cols):
        if cols == self._cols:
            return
        self._cols = cols
        for column in range(3):
            self.columnconfigure(
                column, weight=1 if column < cols else 0,
                uniform="scale" if column < cols else "",
            )
        for index, (_numeric, button) in enumerate(self._buttons):
            button.grid(row=index // cols, column=index % cols, sticky="nsew",
                        padx=T.px(3), pady=T.px(3))

    def select(self, numeric: float):
        self.value = numeric
        self.refresh()
        if self.on_change:
            self.on_change(numeric)

    def refresh(self):
        for numeric, button in self._buttons:
            selected = self.value is not None and abs(self.value - numeric) < 1e-9
            if selected:
                button.restyle(bg=T.ACCENT, fg=T.ON_ACCENT, hover_bg=T.ACCENT_HOVER,
                               font=T.font(10, "bold"))
            else:
                button.restyle(bg=T.SOFT, fg=T.TEXT, hover_bg=T.SOFT_HOVER,
                               font=T.font(10))


# ---- Area gulir -------------------------------------------------------------
def _install_wheel_support(root):
    """Pasang satu penangan roda mouse global untuk seluruh ScrollFrame."""
    if getattr(root, "_sleepcheck_wheel", False):
        return
    root._sleepcheck_wheel = True

    def find(x_root, y_root):
        try:
            widget = root.winfo_containing(x_root, y_root)
        except (KeyError, tk.TclError):
            return None
        while widget is not None:
            if isinstance(widget, ScrollFrame):
                return widget
            widget = getattr(widget, "master", None)
        return None

    def on_wheel(event):
        target = find(event.x_root, event.y_root)
        if target is None:
            return
        delta = event.delta
        if sys.platform == "darwin":
            steps = -delta
        else:
            steps = -int(delta / 120)
            if steps == 0 and delta != 0:  # touchpad presisi: delta kecil
                steps = -1 if delta > 0 else 1
        target.scroll_steps(steps)

    def on_linux(event):
        target = find(event.x_root, event.y_root)
        if target is not None:
            target.scroll_steps(-1 if event.num == 4 else 1)

    root.bind_all("<MouseWheel>", on_wheel, add="+")
    root.bind_all("<Button-4>", on_linux, add="+")
    root.bind_all("<Button-5>", on_linux, add="+")


class ScrollFrame(tk.Frame):
    """Area yang dapat digulir vertikal.

    - Lebar `body` selalu mengikuti viewport (dibatasi `max_width` dan dipusatkan).
    - Scrollbar dipack lebih dulu sehingga tidak pernah terdesak konten.
    - Roda mouse bekerja di mana pun pointer berada di atas area ini.
    """

    def __init__(self, parent, bg=T.BG, max_width=None):
        super().__init__(parent, bg=bg)
        self.max_width = T.px(max_width) if max_width else None
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0,
                                yscrollincrement=T.px(20))
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.body = tk.Frame(self.canvas, bg=bg)
        self._window = self.canvas.create_window((0, 0), window=self.body, anchor="nw")
        self.body.bind("<Configure>", self._on_body_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        _install_wheel_support(self.winfo_toplevel())

    def _on_body_configure(self, _event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        width, x = event.width, 0
        if self.max_width and event.width > self.max_width:
            width = self.max_width
            x = (event.width - width) // 2
        self.canvas.itemconfigure(self._window, width=width)
        self.canvas.coords(self._window, x, 0)

    def scroll_steps(self, steps):
        first, last = self.canvas.yview()
        if first <= 0.0 and last >= 1.0:
            return  # konten muat seluruhnya, tidak perlu menggulir
        multiplier = 1 if sys.platform == "darwin" else 3
        self.canvas.yview_scroll(int(steps * multiplier), "units")

    def scroll_to_top(self):
        self.canvas.yview_moveto(0)


def scroll_page(parent, max_width=T.CONTENT_MAX, pady=20):
    """ScrollFrame penuh dengan wrapper berpadding. Mengembalikan wrapper."""
    scroll = ScrollFrame(parent, max_width=max_width)
    scroll.pack(fill="both", expand=True)
    wrapper = tk.Frame(scroll.body, bg=T.BG)
    wrapper.pack(fill="both", expand=True, padx=T.px(28), pady=T.px(pady))
    return wrapper


# ---- Bar atas & footer ------------------------------------------------------
def centered_row(parent, bg=T.CARD, pady=14):
    """Baris selebar layar dengan isi dipusatkan pada lebar konten maksimum."""
    outer = tk.Frame(parent, bg=bg)
    inner = tk.Frame(outer, bg=bg)
    base = T.px(28)
    inner.pack(fill="x", padx=base, pady=T.px(pady))
    max_width = T.px(T.CONTENT_MAX)

    def fit(event):
        extra = max(0, (event.width - max_width) // 2)
        inner.pack_configure(padx=base + extra)

    outer.bind("<Configure>", fit, add="+")
    return outer, inner


def top_bar(parent, app, title, show_home=True):
    """Bar atas dengan merek, judul layar, dan tombol navigasi (pack side='right')."""
    outer, bar = centered_row(parent, bg=T.CARD, pady=10)
    outer.pack(fill="x", side="top")
    divider(parent).pack(fill="x", side="top")

    size = T.px(30)
    logo = tk.Canvas(bar, width=size, height=size, bg=T.CARD, highlightthickness=0, bd=0)
    logo.create_oval(1, 1, size - 1, size - 1, fill=T.ACCENT_DARK, outline="")
    logo.create_text(size / 2, size / 2, text="S", fill="#FFFFFF", font=T.font(11, "bold"))
    logo.pack(side="left", padx=(0, T.px(10)))

    label(bar, "SleepCheck", size=14, weight="bold", color=T.ACCENT_DARK,
          bg=T.CARD).pack(side="left")
    label(bar, f"· {title}", size=10, color=T.MUTED, bg=T.CARD).pack(
        side="left", padx=(T.px(8), 0))

    if show_home:
        link(bar, "Beranda", lambda: app.show_home(), bg=T.CARD).pack(side="right")
    return bar


def footer_bar(parent):
    """Footer aksi yang menempel di bawah layar. Pack SEBELUM area gulir
    agar tombol tidak pernah terpotong. Mengembalikan frame isi."""
    outer, inner = centered_row(parent, bg=T.CARD, pady=12)
    outer.pack(side="bottom", fill="x")
    divider(outer).place(x=0, y=0, relwidth=1)  # garis tipis di tepi atas footer
    return inner


def badge(parent, text, level, bg=T.CARD):
    color = T.LEVEL_COLORS.get(level, T.NEUTRAL)
    soft = T.LEVEL_SOFT.get(level, T.SOFT)
    wrapper = tk.Frame(parent, bg=soft)
    inner = tk.Label(
        wrapper, text=text, font=T.font(9, "bold"), fg=color, bg=soft,
        padx=T.px(10), pady=T.px(3),
    )
    inner.pack()
    return wrapper
