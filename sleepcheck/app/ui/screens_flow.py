"""Layar alur skrining: wizard, ringkasan, hasil, rincian, riwayat."""

import tkinter as tk
from tkinter import messagebox, ttk

from .. import report
from ..domain.models import scale_label
from . import theme as T
from .widgets import (
    Bar, ProgressBar, ScaleSelector, Screen, badge, centered_row, divider, footer_bar,
    ghost, label, link, panel, primary, scroll_page, top_bar,
)

px = T.px


class WizardScreen(Screen):
    def build(self, step=0):
        self.step = step
        self.steps = self.app.wizard_steps()
        symptoms = self.steps[step]
        self.step_codes = [s.code for s in symptoms]

        top_bar(self, self.app, "Pertanyaan gejala")

        # Kepala langkah + progres
        head, head_inner = centered_row(self, bg=T.CARD, pady=14)
        head.pack(fill="x")
        divider(self).pack(fill="x")
        title_row = tk.Frame(head_inner, bg=T.CARD)
        title_row.pack(fill="x")
        label(
            title_row, f"Langkah {step + 1} dari {len(self.steps)}",
            size=11, weight="bold", color=T.ACCENT_DARK,
        ).pack(side="left")
        self.count_label = label(title_row, "", size=10, color=T.MUTED)
        self.count_label.pack(side="right")
        ProgressBar(head_inner, value=(step + 1) / len(self.steps), bg=T.CARD).pack(
            fill="x", pady=(px(10), 0))

        # Footer aksi (dipack sebelum area gulir -> selalu terlihat)
        footer = footer_bar(self)
        is_last = step == len(self.steps) - 1
        primary(
            footer, "Lihat ringkasan" if is_last else "Lanjut", self._next,
        ).pack(side="right")
        if step > 0:
            ghost(footer, "Kembali", self._prev).pack(side="right", padx=(0, px(10)))
        else:
            ghost(footer, "Batal", self.app.show_home).pack(side="right", padx=(0, px(10)))
        self.status_label = label(footer, "", size=10, color=T.MUTED, wrap=True,
                                  wrap_margin=px(260))
        self.status_label.pack(side="left", fill="x", expand=True)

        wrapper = scroll_page(self)
        for symptom in symptoms:
            box, body = panel(wrapper, padx=22, pady=18)
            box.pack(fill="x", pady=(0, px(12)))

            header = tk.Frame(body, bg=T.CARD)
            header.pack(fill="x")
            tk.Label(header, text=symptom.code, font=T.font(9, "bold"), fg=T.ACCENT_DARK,
                     bg=T.SOFT, padx=px(8), pady=px(2)).pack(side="left")
            label(header, symptom.group.replace("_", " ").title(),
                  size=9, color=T.MUTED).pack(side="left", padx=(px(8), 0))

            label(body, symptom.text, size=12, weight="bold", wrap=True).pack(
                fill="x", pady=(px(10), 0))
            if symptom.help_text:
                label(body, symptom.help_text, size=9, color=T.MUTED, wrap=True).pack(
                    fill="x", pady=(px(2), 0))

            selector = ScaleSelector(
                body,
                value=self.app.answers.get(symptom.code),
                on_change=lambda value, code=symptom.code: self._set(code, value),
            )
            selector.pack(fill="x", pady=(px(12), 0))

        self._update_status()

    def _answered_in_step(self):
        return sum(1 for code in self.step_codes if code in self.app.answers)

    def _update_status(self):
        total_all = len(self.app.kb.symptoms)
        self.count_label.configure(text=f"{len(self.app.answers)} dari {total_all} gejala terjawab")
        done, total = self._answered_in_step(), len(self.step_codes)
        complete = done == total
        self.status_label.configure(
            text=f"{done} dari {total} pertanyaan di langkah ini terjawab",
            fg=T.ACCENT_DARK if complete else T.MUTED,
        )

    def _set(self, code, value):
        self.app.set_answer(code, value)
        self._update_status()

    def _next(self):
        missing = [s for s in self.steps[self.step] if s.code not in self.app.answers]
        if missing:
            self.status_label.configure(
                text=f"Masih ada {len(missing)} pertanyaan yang belum dijawab.",
                fg=T.DANGER,
            )
            return
        if self.step == len(self.steps) - 1:
            self.app.show(ReviewScreen)
        else:
            self.app.show(WizardScreen, step=self.step + 1)

    def _prev(self):
        self.app.show(WizardScreen, step=self.step - 1)


class ReviewScreen(Screen):
    def build(self):
        top_bar(self, self.app, "Ringkasan jawaban")

        footer = footer_bar(self)
        primary(footer, "Hitung hasil", self.app.compute_result).pack(side="right")
        ghost(footer, "Ubah jawaban", lambda: self.app.show(WizardScreen, step=0)).pack(
            side="right", padx=(0, px(10)))

        wrapper = scroll_page(self)

        answered = [(c, v) for c, v in self.app.answers.items() if v > 0]
        confirmed = [(c, v) for c, v in answered if v >= 0.4]
        unknown = [(c, v) for c, v in answered if v < 0.4]
        total_symptoms = len(self.app.kb.symptoms)
        if confirmed:
            summary_msg = (
                f"{len(confirmed)} dari {total_symptoms} gejala terkonfirmasi dialami"
                + (
                    f" ({len(unknown)} dijawab \"Tidak tahu\")."
                    if unknown
                    else ". Gejala dengan jawaban \"Tidak\" tidak ikut dihitung."
                )
            )
        elif unknown:
            summary_msg = (
                f"0 dari {total_symptoms} gejala terkonfirmasi dialami "
                f"({len(unknown)} dijawab \"Tidak tahu\"). Karena belum ada gejala yang "
                f"diketahui pasti, hasil skrining akan berstatus \"Tidak diketahui\"."
            )
        else:
            summary_msg = (
                f"0 dari {total_symptoms} gejala menunjukkan keluhan. "
                f"Gejala dengan jawaban \"Tidak\" tidak ikut dihitung."
            )
        label(
            wrapper,
            summary_msg,
            size=10, color=T.MUTED, bg=T.BG, wrap=True,
        ).pack(fill="x", pady=(0, px(12)))

        box, body = panel(wrapper, padx=22, pady=12)
        box.pack(fill="x")

        if not answered:
            label(
                body,
                "Tidak ada gejala yang dilaporkan. Sistem tidak akan menyimpulkan gangguan apa pun.",
                size=11, color=T.MUTED, wrap=True,
            ).pack(fill="x", pady=px(10))
        else:
            ordered = sorted(answered, key=lambda item: item[0])
            for index, (code, value) in enumerate(ordered):
                symptom = self.app.kb.symptom(code)
                row = tk.Frame(body, bg=T.CARD)
                row.pack(fill="x", pady=px(7))
                row.columnconfigure(1, weight=1)
                label(row, code, size=9, weight="bold", color=T.ACCENT, width=5).grid(
                    row=0, column=0, sticky="nw", pady=(px(2), 0))
                label(row, symptom.text, size=10, wrap=True, wrap_margin=px(210)).grid(
                    row=0, column=1, sticky="ew", padx=px(8))
                label(row, scale_label(value), size=9, weight="bold",
                      color=T.ACCENT_DARK).grid(row=0, column=2, sticky="ne", pady=(px(2), 0))
                if index < len(ordered) - 1:
                    divider(body).pack(fill="x")

        ghost(
            wrapper, "Muat contoh Kasus A (demo)", self.app.load_case_a
        ).pack(anchor="w", pady=(px(16), 0))


class ResultScreen(Screen):
    def build(self, result=None, archived=False):
        self.result = result
        top_bar(self, self.app, "Hasil skrining")

        footer = footer_bar(self)
        primary(footer, "Skrining baru", self.app.start_screening).pack(side="right")
        ghost(footer, "Simpan laporan", self.app.save_report).pack(
            side="right", padx=(0, px(10)))
        if archived:
            ghost(footer, "Riwayat", self.app.show_history).pack(side="left")

        wrapper = scroll_page(self)

        top = result.top
        has_signal = any(item.cf_final > 0 for item in result.disorders)

        hero, hero_body = panel(wrapper, padx=26, pady=22)
        hero.pack(fill="x")

        if not has_signal or top is None:
            has_unknown = result.unknown_count > 0
            if has_unknown:
                label(hero_body, "Tidak diketahui — Belum dapat disimpulkan", size=18, weight="bold",
                      color=T.ACCENT_DARK, wrap=True).pack(fill="x")
                label(
                    hero_body,
                    "Seluruh jawaban Anda hingga akhir adalah 'Tidak tahu' (atau 'Tidak'), tanpa "
                    "satu pun gejala terkonfirmasi (≥ 'Sedikit yakin'). Sesuai pilihan Anda, "
                    "sistem tidak menyimpulkan indikasi gangguan tidur apa pun (0.00%).",
                    size=11, color=T.MUTED, wrap=True,
                ).pack(fill="x", pady=(px(8), 0))
            else:
                label(hero_body, "Tidak ada indikasi terdeteksi", size=18, weight="bold",
                      color=T.ACCENT_DARK, wrap=True).pack(fill="x")
                label(
                    hero_body,
                    "Tidak ada pola gejala yang menonjol pada jawaban Anda. Tetap pantau pola "
                    "tidur; bila keluhan muncul, ulangi skrining.",
                    size=11, color=T.MUTED, wrap=True,
                ).pack(fill="x", pady=(px(8), 0))
        else:
            label(hero_body, "Dugaan utama", size=10, weight="bold", color=T.MUTED).pack(fill="x")
            row = tk.Frame(hero_body, bg=T.CARD)
            row.pack(fill="x", pady=(px(4), 0))
            label(row, top.disorder.name, size=20, weight="bold", color=T.ACCENT_DARK,
                  wrap=True, wrap_margin=px(170)).pack(side="left")
            badge(row, top.level_label, top.level).pack(side="left", padx=(px(12), 0))
            label(hero_body, top.percent_text, size=28, weight="bold",
                  color=T.LEVEL_COLORS.get(top.level, T.ACCENT)).pack(anchor="w")
            label(hero_body, "Tingkat keyakinan sistem (bukan peluang penyakit)",
                  size=9, color=T.MUTED).pack(fill="x")
            label(hero_body, top.advice, size=11, color=T.TEXT, wrap=True).pack(
                fill="x", pady=(px(12), 0))

        label(
            wrapper, "Peringkat seluruh gangguan", size=12, weight="bold", color=T.ACCENT_DARK,
            bg=T.BG,
        ).pack(fill="x", pady=(px(20), px(8)))

        list_card, list_body = panel(wrapper, padx=22, pady=10)
        list_card.pack(fill="x")

        total = len(result.disorders)
        for index, item in enumerate(result.disorders):
            level_color = T.LEVEL_COLORS.get(item.level, T.ACCENT)
            row = tk.Frame(list_body, bg=T.CARD)
            row.pack(fill="x", pady=px(10))
            row.columnconfigure(1, weight=1)

            is_first = item.rank == 1
            tk.Label(
                row, text=f"{item.rank}", font=T.font(11, "bold"),
                fg=T.ON_ACCENT if is_first else T.ACCENT_DARK,
                bg=T.ACCENT if is_first else T.SOFT, width=3, pady=px(3),
            ).grid(row=0, column=0, rowspan=2, sticky="nw", padx=(0, px(12)))

            label(row, item.disorder.name, size=11, weight="bold", wrap=True,
                  wrap_margin=px(230)).grid(row=0, column=1, sticky="w")
            label(row, item.percent_text, size=11, weight="bold", color=level_color).grid(
                row=0, column=2, sticky="e", padx=(px(8), 0))
            link(row, "Rincian", lambda i=item: self.app.show(TraceScreen, item=i),
                 bg=T.CARD).grid(row=0, column=3, sticky="e", padx=(px(4), 0))

            Bar(row, value=item.cf_final, color=level_color, bg=T.CARD).grid(
                row=1, column=1, columnspan=3, sticky="ew", pady=(px(6), 0))

            if index < total - 1:
                divider(list_body).pack(fill="x")

        note, note_body = panel(
            wrapper, padx=18, pady=14, bg=T.LEVEL_SOFT["SEDANG"], border=T.NOTE_LINE)
        note.pack(fill="x", pady=(px(16), 0))
        label(note_body, report.DISCLAIMER, size=9, color=T.NOTE_TEXT,
              bg=T.LEVEL_SOFT["SEDANG"], wrap=True).pack(fill="x")


class TraceScreen(Screen):
    def build(self, item=None):
        top_bar(self, self.app, f"Rincian {item.disorder.code}")

        footer = footer_bar(self)
        ghost(footer, "Kembali ke hasil", self.app.show_last_result).pack(side="right")

        wrapper = tk.Frame(self, bg=T.BG)
        wrapper.pack(fill="both", expand=True, padx=px(28), pady=px(16))

        head, head_body = panel(wrapper, padx=22, pady=16)
        head.pack(fill="x")
        row = tk.Frame(head_body, bg=T.CARD)
        row.pack(fill="x")
        label(row, item.percent_text, size=16, weight="bold",
              color=T.LEVEL_COLORS.get(item.level, T.ACCENT)).pack(side="right")
        label(row, item.disorder.name, size=16, weight="bold", color=T.ACCENT_DARK,
              wrap=True, wrap_margin=px(260)).pack(side="left")
        badge(row, item.level_label, item.level).pack(side="left", padx=(px(10), 0))
        label(head_body, item.disorder.description, size=10, color=T.MUTED, wrap=True).pack(
            fill="x", pady=(px(8), 0))
        label(
            head_body,
            "CF_gabung = CF_lama + (CF_user × CF_pakar) × (1 − CF_lama)",
            size=9, color=T.MUTED, mono=True, wrap=True,
        ).pack(fill="x", pady=(px(8), 0))

        # Ringkasan dipack sebelum tabel agar tidak terdesak keluar saat jendela pendek.
        summary, summary_body = panel(wrapper, padx=20, pady=12)
        summary.pack(side="bottom", fill="x", pady=(px(12), 0))
        label(
            summary_body,
            f"{len(item.trace)} aturan terpicu · CF akhir {item.cf_final:.4f} "
            f"({item.percent_text}) · {item.advice}",
            size=10, color=T.MUTED, wrap=True,
        ).pack(fill="x")

        table_card = tk.Frame(wrapper, bg=T.CARD, highlightbackground=T.LINE,
                              highlightthickness=1, bd=0)
        table_card.pack(fill="both", expand=True, pady=(px(14), 0))

        columns = ("no", "gejala", "jawab", "mb", "md", "pakar", "rule", "gabung")
        style = ttk.Style(self)
        style.configure("Trace.Treeview", font=T.font(9), rowheight=px(28),
                        background=T.CARD, fieldbackground=T.CARD, foreground=T.TEXT,
                        borderwidth=0)
        style.configure("Trace.Treeview.Heading", font=T.font(9, "bold"),
                        foreground=T.ACCENT_DARK, padding=(px(4), px(6)))

        tree = ttk.Treeview(table_card, columns=columns, show="headings", style="Trace.Treeview")
        tree.tag_configure("odd", background="#F6F8FC")
        headings = {
            "no": ("No", 44), "gejala": ("Gejala", 380), "jawab": ("Jawaban", 110),
            "mb": ("MB", 60), "md": ("MD", 60), "pakar": ("CF_pakar", 80),
            "rule": ("CF_rule", 80), "gabung": ("CF gabung", 90),
        }
        for key, (text, width) in headings.items():
            tree.heading(key, text=text)
            tree.column(
                key, width=px(width), minwidth=px(200 if key == "gejala" else 44),
                anchor="w" if key == "gejala" else "center", stretch=(key == "gejala"),
            )

        scrollbar = ttk.Scrollbar(table_card, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y", pady=px(8))
        tree.pack(side="left", fill="both", expand=True, padx=(px(8), 0), pady=px(8))

        if not item.trace:
            if item.level == "TIDAK_DIKETAHUI":
                empty_msg = (
                    "Hanya jawaban 'Tidak tahu' / 'Tidak' (butuh minimal 'Sedikit yakin' ≥ 0.4 "
                    "untuk memicu indikasi)"
                )
            else:
                empty_msg = "Tidak ada gejala aktif untuk gangguan ini"
            tree.insert("", "end", values=("-", empty_msg, "", "", "", "", "", ""))
        for index, step in enumerate(item.trace):
            tree.insert(
                "", "end", tags=("odd",) if index % 2 else (),
                values=(
                    step.order, step.symptom_text, scale_label(step.cf_user),
                    f"{step.mb:.2f}", f"{step.md:.2f}", f"{step.cf_pakar:.4f}",
                    f"{step.cf_rule:.4f}", f"{step.cf_after:.4f}",
                ),
            )


class HistoryScreen(Screen):
    def build(self):
        top_bar(self, self.app, "Riwayat skrining")

        footer = footer_bar(self)
        ghost(footer, "Kembali", self.app.show_home).pack(side="right")

        wrapper = scroll_page(self)

        sessions = self.app.history.sessions()
        label(wrapper, f"{len(sessions)} sesi tersimpan (maksimum 50)",
              size=10, color=T.MUTED, bg=T.BG).pack(fill="x", pady=(0, px(12)))

        if not sessions:
            box, body = panel(wrapper, padx=22, pady=22)
            box.pack(fill="x")
            label(body, "Belum ada riwayat.", size=12, weight="bold").pack(fill="x")
            label(body, "Selesaikan satu skrining untuk mulai mengisi riwayat.",
                  size=10, color=T.MUTED, wrap=True).pack(fill="x", pady=(px(4), 0))
        else:
            for record in sessions:
                self._row(wrapper, record)

    def _row(self, parent, record):
        box, body = panel(parent, padx=20, pady=14)
        box.pack(fill="x", pady=(0, px(10)))

        top = (record.get("disorders") or [{}])[0]
        code = top.get("code", "")
        try:
            name = self.app.kb.disorder(code).name
        except KeyError:
            name = code
        cf = float(top.get("cf_final", 0.0))
        level = top.get("level", "TIDAK_ADA")

        row = tk.Frame(body, bg=T.CARD)
        row.pack(fill="x")
        label(row, self.app.format_stamp(record.get("created_at", 0)),
              size=9, color=T.MUTED).pack(side="right")
        label(row, name, size=12, weight="bold", wrap=True, wrap_margin=px(240)).pack(side="left")
        badge(row, f"{cf * 100:.2f}%", level).pack(side="left", padx=(px(10), 0))

        actions = tk.Frame(body, bg=T.CARD)
        actions.pack(fill="x", pady=(px(8), 0))
        link(actions, "Hapus", lambda r=record: self._delete(r), bg=T.CARD,
             fg=T.DANGER).pack(side="right")
        link(actions, "Lihat hasil", lambda r=record: self.app.open_session(r["id"]),
             bg=T.CARD).pack(side="right")
        label(actions, f"KB {record.get('kb_version', '-')} · "
                       f"{len(record.get('answers', {}))} gejala dijawab",
              size=9, color=T.MUTED, wrap=True, wrap_margin=px(220)).pack(side="left")

    def _delete(self, record):
        if not messagebox.askyesno("Hapus sesi", "Hapus satu sesi skrining ini?"):
            return
        self.app.history.delete_session(record["id"])
        self.app.show_history()
