"""Jendela utama aplikasi dan router antar layar."""

import sys
import time
import tkinter as tk
import traceback
from pathlib import Path
from tkinter import filedialog, messagebox

from .. import report
from ..data.history import record_to_result, result_to_record
from ..domain.engine import evaluate
from . import theme as T
from .screens_core import AboutScreen, HomeScreen, OnboardingScreen, SettingsScreen
from .screens_flow import HistoryScreen, ResultScreen, ReviewScreen, TraceScreen, WizardScreen

STEP_SIZE = 3


def _enable_dpi_awareness():
    """Windows: render tajam pada display scaling 125%/150%. Harus sebelum Tk()."""
    if sys.platform != "win32":
        return
    try:
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError, OSError):
            ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass


class SleepCheckApp(tk.Tk):
    def __init__(self, kb, history, kb_path=None):
        _enable_dpi_awareness()
        super().__init__()
        T.init_scaling(self)

        self.kb = kb
        self.kb_path = Path(kb_path) if kb_path else Path(__file__).resolve().parents[2] / "assets" / "knowledge_base.json"
        self.history = history
        self.answers = {}
        self.last_result = None
        self.pakar_authenticated = False
        self.pakar_username = ""
        self.auth_failed_attempts = 0
        self.auth_locked_until = 0.0

        self.title("SleepCheck — Skrining Gangguan Tidur")
        self.configure(bg=T.BG)
        self._setup_window()

        self.container = tk.Frame(self, bg=T.BG)
        self.container.pack(fill="both", expand=True)

        if self.history.get_setting("consent_accepted", False):
            self.show(HomeScreen)
        else:
            self.show(OnboardingScreen)

    # ---- Jendela ---------------------------------------------------------
    def _setup_window(self):
        """Ukuran awal 1000x760 (logis), dijepit ke ukuran layar agar footer
        dan tombol aksi tidak keluar dari layar, lalu dipusatkan."""
        screen_w, screen_h = self.winfo_screenwidth(), self.winfo_screenheight()
        width = min(T.px(1000), int(screen_w * 0.94))
        height = min(T.px(760), int(screen_h * 0.86))  # sisakan ruang taskbar
        x = max(0, (screen_w - width) // 2)
        y = max(0, (screen_h - height) // 2 - int(screen_h * 0.02))
        self.geometry(f"{width}x{height}+{x}+{y}")
        self.minsize(min(T.px(880), width), min(T.px(620), height))

    def report_callback_exception(self, exc, val, tb):
        """Tampilkan galat callback Tk ke pengguna, bukan diam-diam di konsol."""
        traceback.print_exception(exc, val, tb)
        messagebox.showerror("Terjadi kesalahan", f"{exc.__name__}: {val}")

    # ---- Router ----------------------------------------------------------
    def show(self, screen_class, **kwargs):
        for child in self.container.winfo_children():
            child.destroy()
        try:
            screen = screen_class(self.container, self, **kwargs)
        except Exception as exc:  # layar gagal dibangun: jangan tinggalkan jendela kosong
            traceback.print_exc()
            for child in self.container.winfo_children():
                child.destroy()
            messagebox.showerror(
                "Tidak dapat membuka layar", f"{screen_class.__name__}: {exc}"
            )
            if screen_class is not HomeScreen:
                self.show(HomeScreen)
            return
        screen.pack(fill="both", expand=True)

    def show_home(self):
        self.show(HomeScreen)

    def show_onboarding(self):
        self.show(OnboardingScreen)

    def show_about(self, from_onboarding=False):
        self.show(AboutScreen, from_onboarding=from_onboarding)

    def show_settings(self):
        self.show(SettingsScreen)

    def show_history(self):
        self.show(HistoryScreen)

    def show_manage_kb(self):
        if not self.pakar_authenticated:
            from .screens_admin import PakarLoginScreen
            self.show(PakarLoginScreen)
            return
        from .screens_admin import ManageKBScreen
        self.show(ManageKBScreen)

    def logout_pakar(self):
        self.pakar_authenticated = False
        self.pakar_username = ""
        self.show_home()

    def reload_kb(self):
        from ..domain.knowledge import load_knowledge_base
        self.kb = load_knowledge_base(self.kb_path)

    def show_last_result(self):
        if self.last_result is not None:
            self.show(ResultScreen, result=self.last_result)
        else:
            self.show_home()

    # ---- Alur skrining ---------------------------------------------------
    def wizard_steps(self):
        symptoms = self.kb.symptoms
        return [symptoms[i:i + STEP_SIZE] for i in range(0, len(symptoms), STEP_SIZE)]

    def start_screening(self):
        self.answers = {}
        self.show(WizardScreen, step=0)

    def set_answer(self, code, value):
        self.answers[code] = float(value)

    def accept_consent(self):
        self.history.set_setting("consent_accepted", True)
        self.show_home()

    def load_case_a(self):
        case = self.kb.meta.get("caseA") or {}
        if not case:
            messagebox.showinfo("Demo", "Berkas basis pengetahuan tidak memuat contoh kasus.")
            return
        self.answers = {code: float(value) for code, value in case.items()}
        self.show(ReviewScreen)

    def compute_result(self):
        try:
            result = evaluate(self.answers, self.kb, created_at=time.time())
        except ValueError as exc:
            messagebox.showerror("Tidak dapat menghitung", str(exc))
            return
        self.last_result = result
        self.history.add_session(result_to_record(result))
        self.show(ResultScreen, result=result)

    def open_session(self, session_id):
        record = self.history.get_session(session_id)
        if record is None:
            messagebox.showwarning("Riwayat", "Sesi tidak ditemukan.")
            return
        result = record_to_result(self.kb, record)
        self.last_result = result
        self.show(ResultScreen, result=result, archived=True)

    # ---- Utilitas --------------------------------------------------------
    def save_report(self):
        if self.last_result is None:
            messagebox.showinfo("Laporan", "Belum ada hasil untuk disimpan.")
            return
        stamp = time.strftime("%Y%m%d-%H%M")
        path = filedialog.asksaveasfilename(
            title="Simpan laporan",
            defaultextension=".txt",
            initialfile=f"SleepCheck-{stamp}.txt",
            filetypes=[("Berkas teks", "*.txt"), ("Semua berkas", "*.*")],
        )
        if not path:
            return
        try:
            Path(path).write_text(
                report.build_report_text(self.last_result, self.kb), encoding="utf-8"
            )
        except OSError as exc:
            messagebox.showerror("Gagal menyimpan", str(exc))
            return
        messagebox.showinfo("Laporan tersimpan", f"Laporan disimpan ke:\n{path}")

    @staticmethod
    def format_stamp(timestamp):
        if not timestamp:
            return "-"
        return time.strftime("%d-%m-%Y %H:%M", time.localtime(timestamp))
