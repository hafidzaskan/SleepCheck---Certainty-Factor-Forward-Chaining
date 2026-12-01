"""Layar pendahuluan: onboarding, beranda, tentang, pengaturan."""

import tkinter as tk
from tkinter import messagebox

from .. import report
from . import theme as T
from .widgets import (
    Screen, footer_bar, ghost, label, link, panel, primary, scroll_page, top_bar,
)

px = T.px


class OnboardingScreen(Screen):
    def build(self):
        top_bar(self, self.app, "Selamat datang", show_home=False)

        # Footer dipack sebelum area gulir: tombol selalu terlihat.
        footer = footer_bar(self)
        primary(footer, "Saya mengerti dan setuju", self.app.accept_consent).pack(side="right")
        ghost(
            footer, "Baca metodologi", lambda: self.app.show_about(from_onboarding=True)
        ).pack(side="right", padx=(0, px(10)))

        wrapper = scroll_page(self)
        outer, inner = panel(wrapper, padx=28, pady=26)
        outer.pack(fill="x")

        label(inner, "Skrining Awal Gangguan Tidur", size=22, weight="bold",
              color=T.ACCENT_DARK).pack(fill="x")
        label(
            inner,
            "Aplikasi ini membantu Anda mengenali pola gejala gangguan tidur melalui "
            "21 pertanyaan. Hasil berupa peringkat 6 kemungkinan gangguan beserta tingkat "
            "keyakinan sistem.",
            size=11, color=T.MUTED, wrap=True,
        ).pack(fill="x", pady=(px(8), px(6)))

        for title, text in [
            ("Bukan diagnosis medis",
             "Hasil skrining tidak menggantikan pemeriksaan dokter. Certainty Factor mengukur "
             "keyakinan sistem terhadap pola gejala, bukan peluang Anda menderita penyakit."),
            ("Data tetap di perangkat",
             "Seluruh perhitungan berjalan offline. Jawaban dan riwayat hanya disimpan di "
             "komputer ini dan tidak dikirim ke mana pun."),
            ("Bisa dihapus kapan saja",
             "Anda dapat menghapus seluruh riwayat melalui menu Pengaturan."),
            ("Durasi sekitar 5 menit",
             "21 gejala dibagi menjadi 7 langkah, masing-masing 3 pertanyaan."),
        ]:
            block = tk.Frame(inner, bg=T.CARD)
            block.pack(fill="x", pady=(px(14), 0))
            tk.Frame(block, bg=T.ACCENT, width=px(3)).pack(side="left", fill="y")
            column = tk.Frame(block, bg=T.CARD)
            column.pack(side="left", fill="x", expand=True, padx=(px(12), 0))
            label(column, title, size=11, weight="bold").pack(fill="x")
            label(column, text, size=10, color=T.MUTED, wrap=True).pack(
                fill="x", pady=(px(2), 0))


class HomeScreen(Screen):
    def build(self):
        bar = top_bar(self, self.app, "Beranda", show_home=False)
        link(bar, "Pengaturan", self.app.show_settings, bg=T.CARD).pack(side="right")
        link(bar, "Tentang", self.app.show_about, bg=T.CARD).pack(side="right")
        link(bar, "Riwayat", self.app.show_history, bg=T.CARD).pack(side="right")
        link(bar, "Kelola Pakar", self.app.show_manage_kb, bg=T.CARD).pack(side="right")

        wrapper = scroll_page(self)

        hero = tk.Frame(wrapper, bg=T.ACCENT_DARK)
        hero.pack(fill="x")
        inner = tk.Frame(hero, bg=T.ACCENT_DARK)
        inner.pack(fill="both", expand=True, padx=px(30), pady=px(28))

        label(inner, "Mulai Skrining", size=22, weight="bold", color="#FFFFFF",
              bg=T.ACCENT_DARK).pack(fill="x")
        label(
            inner,
            f"Jawab {len(self.app.kb.symptoms)} gejala sesuai yang Anda rasakan dalam 2 minggu terakhir. "
            f"Sistem akan menghitung tingkat keyakinan untuk {len(self.app.kb.disorders)} gangguan tidur.",
            size=11, color=T.HERO_TEXT, bg=T.ACCENT_DARK, wrap=True,
        ).pack(fill="x", pady=(px(8), px(18)))

        actions = tk.Frame(inner, bg=T.ACCENT_DARK)
        actions.pack(fill="x")
        primary(actions, "Mulai sekarang", self.app.start_screening,
                bg="#FFFFFF", fg=T.ACCENT_DARK).pack(side="left")
        ghost(
            actions, "Isi contoh Kasus A (demo)", self.app.load_case_a,
            fg="#FFFFFF", bg=T.shade(T.ACCENT_DARK, 0.18),
        ).pack(side="left", padx=(px(12), 0))

        last = self.app.history.sessions()
        last_card, body = panel(wrapper, padx=24, pady=18)
        last_card.pack(fill="x", pady=(px(16), 0))
        label(body, "Riwayat terakhir", size=10, weight="bold", color=T.MUTED).pack(fill="x")

        if not last:
            label(body, "Belum ada skrining tersimpan.", size=12, color=T.MUTED).pack(
                fill="x", pady=(px(6), 0))
        else:
            record = last[0]
            top = record.get("disorders", [{}])[0]
            cf = float(top.get("cf_final", 0.0))
            name = top.get("name") or self._disorder_name(top.get("code", ""))
            stamp = self.app.format_stamp(record.get("created_at", 0))
            label(body, name, size=15, weight="bold", wrap=True).pack(
                fill="x", pady=(px(6), 0))
            label(body, f"{cf * 100:.2f}% · {stamp}", size=11,
                  color=T.LEVEL_COLORS.get(top.get("level"), T.MUTED)).pack(fill="x")
            link(body, "Lihat detail", lambda: self.app.open_session(record["id"]),
                 bg=T.CARD).pack(anchor="w", pady=(px(8), 0))

        info, info_body = panel(wrapper, padx=24, pady=16)
        info.pack(fill="x", pady=(px(16), 0))
        meta = self.app.kb.meta
        label(
            info_body,
            f"Basis pengetahuan {self.app.kb.version} · {len(self.app.kb.symptoms)} gejala · "
            f"{len(self.app.kb.disorders)} gangguan · acuan {meta.get('icd', 'ICSD-3')}",
            size=10, color=T.MUTED, wrap=True,
        ).pack(fill="x")
        label(info_body, report.DISCLAIMER, size=9, color=T.MUTED, wrap=True).pack(
            fill="x", pady=(px(6), 0))

    def _disorder_name(self, code):
        try:
            return self.app.kb.disorder(code).name
        except KeyError:
            return code


class AboutScreen(Screen):
    def build(self, from_onboarding=False):
        top_bar(self, self.app, "Tentang & Metodologi", show_home=not from_onboarding)

        footer = footer_bar(self)
        if from_onboarding:
            primary(footer, "Kembali ke disclaimer",
                    self.app.show_onboarding).pack(side="right")
        else:
            ghost(footer, "Kembali", self.app.show_home).pack(side="right")

        wrapper = scroll_page(self)

        sections = [
            ("Cara kerja sistem",
             "Aplikasi memakai Forward Chaining: fakta berupa gejala yang Anda laporkan "
             "dicocokkan dengan aturan IF–THEN untuk setiap gangguan. Setiap aturan membawa "
             "bobot keyakinan pakar (MB dan MD). Ketidakpastian jawaban Anda dihitung dengan "
             "Certainty Factor, lalu digabungkan bertahap untuk setiap gangguan."),
            ("Rumus yang digunakan",
             "CF_pakar = MB − MD\n"
             "CF_rule = CF_user × CF_pakar\n"
             "CF_gabung = CF_lama + CF_baru × (1 − CF_lama)"),
            ("Skala jawaban & kalibrasi ketidakpastian",
             "Tidak = 0.0 · Tidak tahu = 0.2 · Sedikit yakin = 0.4 · "
             "Cukup yakin = 0.6 · Yakin = 0.8 · Sangat yakin = 1.0. "
             "Bila seluruh gejala suatu gangguan hanya dijawab 'Tidak tahu' (< 0.4) atau 'Tidak' "
             "tanpa gejala terkonfirmasi, hasil dikalibrasi menjadi 'Tidak diketahui' (0.00%)."),
            ("Ambang tingkat keyakinan",
             "Indikasi kuat ≥ 70% · Indikasi sedang 40–69% · Indikasi lemah < 40%. "
             "Ambang ini adalah kebijakan aplikasi, bukan ambang diagnosis."),
            ("Basis pengetahuan",
             f"Versi {self.app.kb.version} · {len(self.app.kb.symptoms)} gejala · "
             f"{len(self.app.kb.disorders)} gangguan · {len(self.app.kb.rules)} aturan. "
             f"Catatan: {self.app.kb.meta.get('calibration', '-')}"),
            ("Disclaimer",
             report.DISCLAIMER + " Konsultasikan keluhan Anda kepada dokter untuk pemeriksaan "
             "dan diagnosis yang sah."),
        ]

        for title, text in sections:
            box, body = panel(wrapper, padx=24, pady=18)
            box.pack(fill="x", pady=(0, px(12)))
            label(body, title, size=12, weight="bold", color=T.ACCENT_DARK).pack(fill="x")
            is_formula = title == "Rumus yang digunakan"
            label(body, text, size=10, color=T.TEXT, wrap=True, mono=is_formula).pack(
                fill="x", pady=(px(6), 0))

        label(wrapper, "Aplikasi ini dibuat untuk keperluan tugas akademik.",
              size=9, color=T.MUTED, bg=T.BG).pack(fill="x", pady=(px(4), 0))


class SettingsScreen(Screen):
    def build(self):
        top_bar(self, self.app, "Pengaturan")

        footer = footer_bar(self)
        ghost(footer, "Kembali", self.app.show_home).pack(side="right")

        wrapper = scroll_page(self)
        box, body = panel(wrapper, padx=24, pady=20)
        box.pack(fill="x")

        label(body, "Data & privasi", size=12, weight="bold", color=T.ACCENT_DARK).pack(fill="x")
        label(
            body,
            f"Riwayat disimpan lokal di:\n{self.app.history.path}",
            size=10, color=T.MUTED, wrap=True,
        ).pack(fill="x", pady=(px(6), 0))

        row = tk.Frame(body, bg=T.CARD)
        row.pack(fill="x", pady=(px(14), 0))
        ghost(row, "Hapus semua riwayat", self._clear_history, fg=T.DANGER).pack(side="left")
        ghost(row, "Tampilkan ulang disclaimer", self._reset_consent).pack(
            side="left", padx=(px(10), 0))
        ghost(row, "Kelola Basis Pengetahuan (Pakar)", self.app.show_manage_kb).pack(
            side="left", padx=(px(10), 0))

        label(
            body,
            f"Tersimpan: {len(self.app.history.sessions())} sesi "
            f"(maksimum 50 sesi terakhir).",
            size=9, color=T.MUTED,
        ).pack(fill="x", pady=(px(14), 0))

    def _clear_history(self):
        if not messagebox.askyesno(
            "Hapus riwayat", "Seluruh riwayat skrining akan dihapus permanen. Lanjutkan?"
        ):
            return
        self.app.history.clear_sessions()
        messagebox.showinfo("Selesai", "Seluruh riwayat telah dihapus.")
        self.app.show_settings()

    def _reset_consent(self):
        self.app.history.set_setting("consent_accepted", False)
        self.app.show_onboarding()
