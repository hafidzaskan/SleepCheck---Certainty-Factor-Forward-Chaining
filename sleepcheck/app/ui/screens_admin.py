"""Layar Kelola Basis Pengetahuan (Knowledge Acquisition Facility).

Memungkinkan pakar/pengguna menambah gangguan baru, gejala baru, dan aturan
secara langsung melalui antarmuka grafis (GUI) tanpa menyentuh kodingan.
"""

import copy
import json
import shutil
import time
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

from ..domain.auth import build_auth_record, verify_pakar_login
from ..domain.knowledge import KnowledgeBase, load_knowledge_base, validate
from ..domain.models import Disorder, Rule, Symptom
from . import theme as T
from .widgets import (
    Screen, divider, footer_bar, ghost, label, panel, primary, scroll_page, top_bar,
)

px = T.px
MAX_AUTH_ATTEMPTS = 5
AUTH_LOCK_SECONDS = 30


class PakarLoginScreen(Screen):
    """Gerbang autentikasi sebelum mengakses modul Kelola Pengetahuan."""

    def build(self):
        top_bar(self, self.app, "Autentikasi Pakar", show_home=True)

        footer = footer_bar(self)
        ghost(footer, "Kembali ke Beranda", self.app.show_home).pack(side="right")

        wrapper = scroll_page(self)
        box, body = panel(wrapper, padx=28, pady=24)
        box.pack(fill="x")

        label(
            body, "Autentikasi Akses Pakar", size=16, weight="bold", color=T.ACCENT_DARK
        ).pack(fill="x")
        label(
            body,
            "Untuk menjaga keutuhan basis pengetahuan (ICSD-3) agar tidak diubah secara "
            "sembarangan, penambahan gangguan, gejala, dan bobot CF memerlukan login pakar.",
            size=10, color=T.MUTED, wrap=True,
        ).pack(fill="x", pady=(px(4), px(16)))

        label(body, "Username Pakar:", size=10, weight="bold").pack(anchor="w")
        self.entry_user = tk.Entry(body, font=T.font(11), bg="#F8FAFC", relief="solid", bd=1)
        self.entry_user.pack(fill="x", pady=(px(4), px(12)), ipady=px(5))

        label(body, "Kata Sandi:", size=10, weight="bold").pack(anchor="w")
        self.entry_pass = tk.Entry(
            body, font=T.font(11), bg="#F8FAFC", relief="solid", bd=1, show="•"
        )
        self.entry_pass.pack(fill="x", pady=(px(4), px(8)), ipady=px(5))

        self.var_show_pass = tk.BooleanVar(value=False)
        tk.Checkbutton(
            body,
            text="Tampilkan kata sandi",
            variable=self.var_show_pass,
            command=self._toggle_password_visibility,
            bg=T.CARD,
            font=T.font(9),
            activebackground=T.CARD,
        ).pack(anchor="w", pady=(0, px(10)))

        self.error_label = label(body, "", size=9, weight="bold", color=T.DANGER, wrap=True)
        self.error_label.pack(fill="x", pady=(0, px(10)))

        actions = tk.Frame(body, bg=T.CARD)
        actions.pack(fill="x")
        primary(actions, "Masuk ke Kelola Pakar", self._attempt_login).pack(side="left")

        self.entry_user.bind("<Return>", lambda _e: self.entry_pass.focus_set())
        self.entry_pass.bind("<Return>", lambda _e: self._attempt_login())
        self.entry_user.focus_set()

    def _toggle_password_visibility(self):
        self.entry_pass.configure(show="" if self.var_show_pass.get() else "•")

    def _attempt_login(self):
        now = time.time()
        if now < self.app.auth_locked_until:
            wait = int(self.app.auth_locked_until - now) + 1
            self.error_label.configure(
                text=f"Terlalu banyak percobaan gagal. Coba lagi dalam {wait} detik."
            )
            return

        username = self.entry_user.get().strip()
        password = self.entry_pass.get()
        if not username or not password:
            self.error_label.configure(text="Username dan kata sandi wajib diisi.")
            return

        stored_auth = self.app.history.get_setting("pakar_auth")
        if verify_pakar_login(username, password, stored_auth=stored_auth):
            self.app.auth_failed_attempts = 0
            self.app.auth_locked_until = 0.0
            self.app.pakar_authenticated = True
            self.app.pakar_username = username
            self.app.show_manage_kb()
            return

        self.app.auth_failed_attempts += 1
        remaining = MAX_AUTH_ATTEMPTS - self.app.auth_failed_attempts
        if remaining <= 0:
            self.app.auth_failed_attempts = 0
            self.app.auth_locked_until = now + AUTH_LOCK_SECONDS
            self.error_label.configure(
                text=f"Akses dikunci sementara selama {AUTH_LOCK_SECONDS} detik karena salah berulang kali."
            )
        else:
            self.error_label.configure(
                text=f"Username atau kata sandi salah. Sisa percobaan: {remaining}."
            )
        self.entry_pass.delete(0, tk.END)


class ManageKBScreen(Screen):
    def build(self):
        if not getattr(self.app, "pakar_authenticated", False):
            self.after_idle(self.app.show_manage_kb)
            return

        top_bar(self, self.app, "Kelola Pengetahuan (Pakar)", show_home=True)

        footer = footer_bar(self)
        ghost(footer, "Kembali ke Beranda", self.app.show_home).pack(side="right")
        ghost(
            footer, "Kunci Akses (Logout)", self.app.logout_pakar,
        ).pack(side="right", padx=(0, px(10)))
        ghost(
            footer, "Reset ke Data Default", self._reset_to_default,
            fg=T.DANGER
        ).pack(side="left")

        wrapper = scroll_page(self)

        # 1. Info Header
        info_box, info_body = panel(wrapper, padx=22, pady=16)
        info_box.pack(fill="x", pady=(0, px(14)))

        label(info_body, "Knowledge Acquisition Facility", size=14, weight="bold",
              color=T.ACCENT_DARK).pack(fill="x")
        label(
            info_body,
            "Subsistem akuisisi pengetahuan memungkinkan pakar mengelola dan menambahkan gangguan tidur, "
            "gejala, serta bobot aturan (MB/MD) secara langsung tanpa mengubah source code logika inferensi.",
            size=10, color=T.MUTED, wrap=True,
        ).pack(fill="x", pady=(px(4), px(10)))

        pakar_user = getattr(self.app, "pakar_username", "") or "pakar"
        stats_text = (
            f"Sesi Pakar: {pakar_user}  •  "
            f"{len(self.app.kb.disorders)} Gangguan  •  "
            f"{len(self.app.kb.symptoms)} Gejala  •  "
            f"{len(self.app.kb.rules)} Aturan  •  "
            f"Versi: {self.app.kb.version}"
        )
        label(info_body, stats_text, size=10, weight="bold", color=T.TEXT).pack(fill="x")

        # 2. Daftar Gangguan Saat Ini
        list_box, list_body = panel(wrapper, padx=22, pady=16)
        list_box.pack(fill="x", pady=(0, px(14)))

        label(list_body, "Daftar Gangguan Terdaftar", size=12, weight="bold",
              color=T.ACCENT_DARK).pack(fill="x", pady=(0, px(8)))

        for d in self.app.kb.disorders:
            rules_cnt = len(self.app.kb.rules_for(d.code))
            row = tk.Frame(list_body, bg=T.CARD)
            row.pack(fill="x", pady=px(2))
            label(row, f"[{d.code}]", size=10, weight="bold", color=T.ACCENT).pack(side="left", padx=(0, px(8)))
            label(row, d.name, size=10, weight="bold", color=T.TEXT).pack(side="left")
            label(row, f"— {rules_cnt} aturan relasi", size=10, color=T.MUTED).pack(side="left", padx=(px(8), 0))

        # 3. Formulir Tambah Gangguan Baru
        form_box, form_body = panel(wrapper, padx=22, pady=18)
        form_box.pack(fill="x", pady=(0, px(14)))

        label(form_body, "Tambah Gangguan Baru", size=13, weight="bold",
              color=T.ACCENT_DARK).pack(fill="x")
        label(
            form_body,
            "Isi formulir di bawah ini untuk mendaftarkan gangguan tidur baru dan aturan pendukungnya.",
            size=10, color=T.MUTED, wrap=True,
        ).pack(fill="x", pady=(px(2), px(12)))

        # Entitas Gangguan
        next_d_code = f"G{len(self.app.kb.disorders) + 1}"
        d_frame = tk.Frame(form_body, bg=T.CARD)
        d_frame.pack(fill="x", pady=(0, px(10)))

        # Kode Gangguan
        col1 = tk.Frame(d_frame, bg=T.CARD)
        col1.pack(side="left", fill="x", expand=True, padx=(0, px(10)))
        label(col1, "Kode Gangguan:", size=10, weight="bold").pack(anchor="w")
        self.entry_d_code = tk.Entry(col1, font=T.font(10), bg="#F8FAFC", relief="solid", bd=1)
        self.entry_d_code.insert(0, next_d_code)
        self.entry_d_code.pack(fill="x", pady=(px(4), 0), ipady=px(4))

        # Nama Gangguan
        col2 = tk.Frame(d_frame, bg=T.CARD)
        col2.pack(side="left", fill="x", expand=True)
        label(col2, "Nama Gangguan:", size=10, weight="bold").pack(anchor="w")
        self.entry_d_name = tk.Entry(col2, font=T.font(10), bg="#F8FAFC", relief="solid", bd=1)
        self.entry_d_name.insert(0, "Bruxism (Mengertakkan Gigi)")
        self.entry_d_name.pack(fill="x", pady=(px(4), 0), ipady=px(4))

        # Deskripsi
        label(form_body, "Deskripsi Singkat:", size=10, weight="bold").pack(anchor="w", pady=(px(6), 0))
        self.entry_d_desc = tk.Entry(form_body, font=T.font(10), bg="#F8FAFC", relief="solid", bd=1)
        self.entry_d_desc.insert(0, "Kondisi menggesekkan, mengertakkan, atau mengatupkan gigi tanpa sadar saat tidur.")
        self.entry_d_desc.pack(fill="x", pady=(px(4), px(10)), ipady=px(4))

        # Saran Rujukan
        label(form_body, "Saran Rujukan Medis:", size=10, weight="bold").pack(anchor="w")
        self.entry_d_advice = tk.Entry(form_body, font=T.font(10), bg="#F8FAFC", relief="solid", bd=1)
        self.entry_d_advice.insert(0, "Konsultasi ke dokter gigi spesialis untuk pembuatan pelindung gigi (night guard).")
        self.entry_d_advice.pack(fill="x", pady=(px(4), px(14)), ipady=px(4))

        divider(form_body).pack(fill="x", pady=(0, px(14)))

        # Bagian Aturan & Gejala
        label(form_body, "Aturan Gejala & Bobot Pakar (Certainty Factor)", size=12,
              weight="bold", color=T.ACCENT_DARK).pack(fill="x")
        label(
            form_body,
            "Tentukan gejala dan nilai kepastian pakar (MB: 0.0 - 1.0, MD: 0.0 - 1.0) untuk gangguan baru ini.",
            size=10, color=T.MUTED, wrap=True,
        ).pack(fill="x", pady=(px(2), px(10)))

        # Mode Gejala: Pilih yang Ada atau Tambah Gejala Baru
        self.var_is_new_symptom = tk.BooleanVar(value=True)
        chk_frame = tk.Frame(form_body, bg=T.CARD)
        chk_frame.pack(fill="x", pady=(0, px(8)))

        chk = tk.Checkbutton(
            chk_frame, text="Buat gejala baru khusus untuk gangguan ini",
            variable=self.var_is_new_symptom, command=self._toggle_symptom_mode,
            bg=T.CARD, font=T.font(10, "bold"), activebackground=T.CARD
        )
        chk.pack(anchor="w")

        # Kontainer penampung mode gejala
        self.sym_container = tk.Frame(form_body, bg=T.CARD)
        self.sym_container.pack(fill="x")

        # Container Gejala Baru
        self.frame_new_sym = tk.Frame(self.sym_container, bg=T.SOFT, padx=px(12), pady=px(10))

        next_s_code = f"S{len(self.app.kb.symptoms) + 1:02d}"
        ns_row = tk.Frame(self.frame_new_sym, bg=T.SOFT)
        ns_row.pack(fill="x")

        ns_c1 = tk.Frame(ns_row, bg=T.SOFT)
        ns_c1.pack(side="left", padx=(0, px(10)))
        label(ns_c1, "Kode Gejala:", size=9, weight="bold", bg=T.SOFT).pack(anchor="w")
        self.entry_s_code = tk.Entry(ns_c1, width=8, font=T.font(10), bg="#FFFFFF", relief="solid", bd=1)
        self.entry_s_code.insert(0, next_s_code)
        self.entry_s_code.pack(pady=(px(2), 0), ipady=px(3))

        ns_c2 = tk.Frame(ns_row, bg=T.SOFT)
        ns_c2.pack(side="left", padx=(0, px(10)))
        label(ns_c2, "Kategori:", size=9, weight="bold", bg=T.SOFT).pack(anchor="w")
        self.combo_s_group = ttk.Combobox(
            ns_c2, values=["KUALITAS", "DURASI", "DAMPAK_SIANG", "GERAKAN", "JADWAL"],
            width=14, state="readonly"
        )
        self.combo_s_group.set("KUALITAS")
        self.combo_s_group.pack(pady=(px(2), 0), ipady=px(2))

        ns_c3 = tk.Frame(ns_row, bg=T.SOFT)
        ns_c3.pack(side="left", fill="x", expand=True)
        label(ns_c3, "Teks Pertanyaan Gejala:", size=9, weight="bold", bg=T.SOFT).pack(anchor="w")
        self.entry_s_text = tk.Entry(ns_c3, font=T.font(10), bg="#FFFFFF", relief="solid", bd=1)
        self.entry_s_text.insert(0, "Rahang terasa kaku, nyeri, atau gigi ngilu saat bangun tidur")
        self.entry_s_text.pack(fill="x", pady=(px(2), 0), ipady=px(3))

        # Container Gejala Lama (Dropdown)
        self.frame_old_sym = tk.Frame(self.sym_container, bg=T.CARD)
        label(self.frame_old_sym, "Pilih Gejala yang Sudah Ada:", size=9, weight="bold").pack(anchor="w")
        symptom_options = [f"{s.code} - {s.text[:55]}..." for s in self.app.kb.symptoms]
        self.combo_existing_sym = ttk.Combobox(self.frame_old_sym, values=symptom_options, state="readonly")
        if symptom_options:
            self.combo_existing_sym.current(0)
        self.combo_existing_sym.pack(fill="x", pady=(px(2), 0), ipady=px(2))

        # Input Bobot MB, MD, Catatan
        weight_row = tk.Frame(form_body, bg=T.CARD)
        weight_row.pack(fill="x", pady=(0, px(10)))

        mb_col = tk.Frame(weight_row, bg=T.CARD)
        mb_col.pack(side="left", padx=(0, px(12)))
        label(mb_col, "Nilai MB (0.0 - 1.0):", size=9, weight="bold").pack(anchor="w")
        self.entry_mb = tk.Entry(mb_col, width=12, font=T.font(10), bg="#F8FAFC", relief="solid", bd=1)
        self.entry_mb.insert(0, "0.85")
        self.entry_mb.pack(pady=(px(2), 0), ipady=px(3))

        md_col = tk.Frame(weight_row, bg=T.CARD)
        md_col.pack(side="left", padx=(0, px(12)))
        label(md_col, "Nilai MD (0.0 - 1.0):", size=9, weight="bold").pack(anchor="w")
        self.entry_md = tk.Entry(md_col, width=12, font=T.font(10), bg="#F8FAFC", relief="solid", bd=1)
        self.entry_md.insert(0, "0.10")
        self.entry_md.pack(pady=(px(2), 0), ipady=px(3))

        note_col = tk.Frame(weight_row, bg=T.CARD)
        note_col.pack(side="left", fill="x", expand=True)
        label(note_col, "Catatan Aturan / Sitasi Medis:", size=9, weight="bold").pack(anchor="w")
        self.entry_note = tk.Entry(note_col, font=T.font(10), bg="#F8FAFC", relief="solid", bd=1)
        self.entry_note.insert(0, "Nyeri rahang pagi hari indikasi khas bruxism.")
        self.entry_note.pack(fill="x", pady=(px(2), 0), ipady=px(3))

        # Tombol Tambah Aturan
        btn_add_rule = ghost(form_body, "+ Tambahkan Aturan ini ke Daftar", self._add_staged_rule)
        btn_add_rule.pack(anchor="w", pady=(0, px(12)))

        # Tabel Antrean Aturan yang akan disimpan
        label(form_body, "Daftar Aturan yang Siap Disimpan:", size=10, weight="bold", color=T.ACCENT_DARK).pack(anchor="w")
        self.staged_rules_frame = tk.Frame(form_body, bg=T.SOFT, padx=px(10), pady=px(8))
        self.staged_rules_frame.pack(fill="x", pady=(px(4), px(16)))

        self.staged_rules = []
        self.staged_new_symptoms = {}

        # Default staged rule untuk kemudahan pengujian demo
        self._add_default_demo_rule()
        self._render_staged_rules()

        # Tombol Simpan Final
        btn_save = primary(form_body, "Simpan Gangguan ke Basis Pengetahuan", self._save_all)
        btn_save.pack(anchor="w")

        self._toggle_symptom_mode()

        # 4. Keamanan Akun Pakar (Ubah Kata Sandi)
        auth_box, auth_body = panel(wrapper, padx=22, pady=18)
        auth_box.pack(fill="x", pady=(0, px(14)))

        label(auth_body, "Keamanan Akun Pakar", size=13, weight="bold",
              color=T.ACCENT_DARK).pack(fill="x")
        label(
            auth_body,
            "Ubah kata sandi akun pakar agar akses penambahan gangguan tetap terlindungi.",
            size=10, color=T.MUTED, wrap=True,
        ).pack(fill="x", pady=(px(2), px(10)))

        auth_grid = tk.Frame(auth_body, bg=T.CARD)
        auth_grid.pack(fill="x", pady=(0, px(10)))

        c_old = tk.Frame(auth_grid, bg=T.CARD)
        c_old.pack(side="left", fill="x", expand=True, padx=(0, px(8)))
        label(c_old, "Sandi Lama:", size=9, weight="bold").pack(anchor="w")
        self.entry_old_pass = tk.Entry(c_old, font=T.font(10), bg="#F8FAFC", relief="solid", bd=1, show="•")
        self.entry_old_pass.pack(fill="x", pady=(px(2), 0), ipady=px(3))

        c_new = tk.Frame(auth_grid, bg=T.CARD)
        c_new.pack(side="left", fill="x", expand=True, padx=(0, px(8)))
        label(c_new, "Sandi Baru (min. 4):", size=9, weight="bold").pack(anchor="w")
        self.entry_new_pass = tk.Entry(c_new, font=T.font(10), bg="#F8FAFC", relief="solid", bd=1, show="•")
        self.entry_new_pass.pack(fill="x", pady=(px(2), 0), ipady=px(3))

        c_conf = tk.Frame(auth_grid, bg=T.CARD)
        c_conf.pack(side="left", fill="x", expand=True)
        label(c_conf, "Konfirmasi Sandi Baru:", size=9, weight="bold").pack(anchor="w")
        self.entry_conf_pass = tk.Entry(c_conf, font=T.font(10), bg="#F8FAFC", relief="solid", bd=1, show="•")
        self.entry_conf_pass.pack(fill="x", pady=(px(2), 0), ipady=px(3))

        ghost(auth_body, "Perbarui Kata Sandi Pakar", self._update_credentials).pack(anchor="w")

    def _toggle_symptom_mode(self):
        if self.var_is_new_symptom.get():
            self.frame_old_sym.pack_forget()
            self.frame_new_sym.pack(fill="x", pady=(0, px(10)))
        else:
            self.frame_new_sym.pack_forget()
            self.frame_old_sym.pack(fill="x", pady=(0, px(10)))

    def _add_default_demo_rule(self):
        """Memasukkan 1 aturan default agar dosen langsung melihat contoh siap pakai."""
        s_code = f"S{len(self.app.kb.symptoms) + 1:02d}"
        self.staged_new_symptoms[s_code] = {
            "code": s_code,
            "group": "KUALITAS",
            "text": "Rahang terasa kaku, nyeri, atau gigi ngilu saat bangun tidur",
            "helpText": "Sering disertai suara kertakan gigi yang didengar orang lain.",
        }
        self.staged_rules.append({
            "symptom_code": s_code,
            "symptom_text": "Rahang terasa kaku, nyeri, atau gigi ngilu saat bangun tidur",
            "mb": 0.85,
            "md": 0.10,
            "cf_pakar": 0.75,
            "note": "Nyeri rahang pagi hari indikasi kuat bruxism.",
        })

    def _add_staged_rule(self):
        try:
            mb = float(self.entry_mb.get().strip())
            md = float(self.entry_md.get().strip())
        except ValueError:
            messagebox.showerror("Format Salah", "Nilai MB dan MD harus berupa angka desimal (contoh: 0.8)")
            return

        if not (0.0 <= md <= mb <= 1.0):
            messagebox.showerror(
                "Bobot Tidak Sah",
                f"Syarat Certainty Factor: 0.0 <= MD <= MB <= 1.0.\nDidapat MB={mb}, MD={md}."
            )
            return

        note = self.entry_note.get().strip()

        if self.var_is_new_symptom.get():
            s_code = self.entry_s_code.get().strip().upper()
            s_text = self.entry_s_text.get().strip()
            s_group = self.combo_s_group.get()
            if not s_code or not s_text:
                messagebox.showerror("Data Belum Lengkap", "Kode dan Teks Gejala Baru wajib diisi.")
                return

            self.staged_new_symptoms[s_code] = {
                "code": s_code,
                "group": s_group,
                "text": s_text,
                "helpText": "Ditambahkan melalui antarmuka Kelola Pengetahuan.",
            }
            sym_text_display = s_text
        else:
            selected = self.combo_existing_sym.get()
            if not selected:
                messagebox.showerror("Pilih Gejala", "Silakan pilih salah satu gejala yang tersedia.")
                return
            s_code = selected.split(" - ")[0].strip()
            sym_text_display = self.app.kb.symptom(s_code).text

        # Periksa duplikasi gejala di antrean aturan
        if any(r["symptom_code"] == s_code for r in self.staged_rules):
            messagebox.showwarning("Gejala Sudah Terdaftar", f"Gejala {s_code} sudah ada di daftar aturan untuk gangguan ini.")
            return

        self.staged_rules.append({
            "symptom_code": s_code,
            "symptom_text": sym_text_display,
            "mb": mb,
            "md": md,
            "cf_pakar": mb - md,
            "note": note,
        })
        self._render_staged_rules()

    def _render_staged_rules(self):
        for child in self.staged_rules_frame.winfo_children():
            child.destroy()

        if not self.staged_rules:
            label(self.staged_rules_frame, "Belum ada aturan yang ditambahkan. Gangguan wajib memiliki minimal 1 aturan.",
                  size=9, color=T.MUTED, bg=T.SOFT).pack(anchor="w")
            return

        for idx, r in enumerate(self.staged_rules):
            row = tk.Frame(self.staged_rules_frame, bg=T.SOFT)
            row.pack(fill="x", pady=px(2))

            txt = f"• [{r['symptom_code']}] {r['symptom_text'][:42]}... | MB={r['mb']:.2f}, MD={r['md']:.2f} (CF Pakar={r['cf_pakar']:.2f})"
            label(row, txt, size=9, color=T.TEXT, bg=T.SOFT).pack(side="left")

            def make_del(i):
                return lambda: self._delete_staged_rule(i)

            del_btn = tk.Button(row, text="Hapus", command=make_del(idx), font=T.font(8), fg=T.DANGER, bg=T.SOFT, bd=0, cursor="hand2")
            del_btn.pack(side="right", padx=(px(6), 0))

    def _delete_staged_rule(self, index):
        rule = self.staged_rules.pop(index)
        # Jika gejala baru tidak dipakai lagi di staged rules lainnya, hapus dari draft
        s_code = rule["symptom_code"]
        if not any(r["symptom_code"] == s_code for r in self.staged_rules):
            self.staged_new_symptoms.pop(s_code, None)
        self._render_staged_rules()

    def _require_auth(self) -> bool:
        if getattr(self.app, "pakar_authenticated", False):
            return True
        messagebox.showerror("Akses Ditolak", "Autentikasi pakar diperlukan untuk mengubah basis pengetahuan.")
        self.app.show_manage_kb()
        return False

    def _update_credentials(self):
        if not self._require_auth():
            return
        old_pass = self.entry_old_pass.get()
        new_pass = self.entry_new_pass.get()
        conf_pass = self.entry_conf_pass.get()
        username = getattr(self.app, "pakar_username", "") or "pakar"
        stored_auth = self.app.history.get_setting("pakar_auth")

        if not verify_pakar_login(username, old_pass, stored_auth=stored_auth):
            messagebox.showerror("Sandi Salah", "Kata sandi lama tidak sesuai.")
            return
        if new_pass != conf_pass:
            messagebox.showerror("Tidak Cocok", "Konfirmasi kata sandi baru tidak cocok.")
            return
        try:
            record = build_auth_record(username, new_pass)
        except ValueError as exc:
            messagebox.showerror("Kata Sandi Tidak Valid", str(exc))
            return

        self.app.history.set_setting("pakar_auth", record)
        self.entry_old_pass.delete(0, tk.END)
        self.entry_new_pass.delete(0, tk.END)
        self.entry_conf_pass.delete(0, tk.END)
        messagebox.showinfo("Berhasil", "Kata sandi pakar berhasil diperbarui dan tersimpan.")

    def _save_all(self):
        if not self._require_auth():
            return
        d_code = self.entry_d_code.get().strip().upper()
        d_name = self.entry_d_name.get().strip()
        d_desc = self.entry_d_desc.get().strip()
        d_advice = self.entry_d_advice.get().strip()

        if not d_code or not d_name:
            messagebox.showerror("Data Belum Lengkap", "Kode dan Nama Gangguan wajib diisi.")
            return

        if any(d.code == d_code for d in self.app.kb.disorders):
            messagebox.showerror("Kode Duplikat", f"Kode gangguan '{d_code}' sudah dipakai oleh gangguan lain.")
            return

        if not self.staged_rules:
            messagebox.showerror("Aturan Kosong", "Setiap gangguan wajib memiliki minimal 1 aturan relasi gejala.")
            return

        # 1. Siapkan data baru
        kb_path = self.app.kb_path
        with open(kb_path, "r", encoding="utf-8") as f:
            raw = json.load(f)

        data = copy.deepcopy(raw)

        # Tambahkan gejala baru yang belum ada
        existing_s_codes = {s["code"] for s in data["symptoms"]}
        for s_code, s_obj in self.staged_new_symptoms.items():
            if s_code not in existing_s_codes:
                data["symptoms"].append(s_obj)

        # Tambahkan gangguan baru
        data["disorders"].append({
            "code": d_code,
            "name": d_name,
            "description": d_desc,
            "referralAdvice": d_advice,
        })

        # Tambahkan aturan baru
        for r in self.staged_rules:
            rule_id = f"R-{d_code}-{r['symptom_code']}"
            data["rules"].append({
                "id": rule_id,
                "disorderCode": d_code,
                "symptomCode": r["symptom_code"],
                "mb": r["mb"],
                "md": r["md"],
                "note": r["note"] or f"Aturan {d_code} - {r['symptom_code']}",
            })

        # Update metadata
        data["meta"]["symptomCount"] = len(data["symptoms"])
        data["meta"]["disorderCount"] = len(data["disorders"])

        # 2. Validasi in-memory sebelum menulis ke file
        symptoms = [Symptom(code=i["code"], text=i["text"], group=i.get("group", "UMUM"), help_text=i.get("helpText", "")) for i in data["symptoms"]]
        disorders = [Disorder(code=i["code"], name=i["name"], description=i.get("description", ""), referral_advice=i.get("referralAdvice", "")) for i in data["disorders"]]
        rules = [Rule(id=i["id"], disorder_code=i["disorderCode"], symptom_code=i["symptomCode"], mb=float(i["mb"]), md=float(i["md"]), note=i.get("note", "")) for i in data["rules"]]
        test_kb = KnowledgeBase(
            version=data.get("version", ""),
            symptoms=symptoms,
            disorders=disorders,
            rules=rules,
            thresholds=data.get("thresholds", {}),
            meta=data.get("meta", {}),
        )

        problems = validate(test_kb)
        if problems:
            messagebox.showerror("Gagal Validasi", "Sistem menolak perubahan karena:\n" + "\n".join(f"• {p}" for p in problems))
            return

        # 3. Tulis ke file JSON
        try:
            with open(kb_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except OSError as exc:
            messagebox.showerror("Gagal Menyimpan", f"Terjadi kesalahan penulisan berkas: {exc}")
            return

        # 4. Reload KB di aplikasi utama
        self.app.reload_kb()

        messagebox.showinfo(
            "Berhasil Disimpan!",
            f"Gangguan '{d_name}' ({d_code}) berhasil ditambahkan ke sistem!\n\n"
            f"Basis data sekarang memiliki {len(self.app.kb.disorders)} gangguan dan "
            f"{len(self.app.kb.symptoms)} gejala.\n"
            f"Gangguan baru langsung aktif di kuisioner dan proses skrining."
        )

        # Refresh layar
        self.app.show(ManageKBScreen)

    def _reset_to_default(self):
        if not self._require_auth():
            return
        if not messagebox.askyesno(
            "Konfirmasi Reset",
            "Apakah Anda yakin ingin mengembalikan seluruh basis pengetahuan ke kondisi awal (6 gangguan)?\n"
            "Semua data yang baru ditambahkan akan dihapus."
        ):
            return

        backup_path = self.app.kb_path.parent / "knowledge_base_backup.json"
        if not backup_path.exists():
            messagebox.showerror("Gagal", "File cadangan awal (backup) tidak ditemukan.")
            return

        try:
            shutil.copyfile(backup_path, self.app.kb_path)
            self.app.reload_kb()
            messagebox.showinfo("Selesai", "Basis pengetahuan berhasil dikembalikan ke kondisi default awal.")
            self.app.show(ManageKBScreen)
        except OSError as exc:
            messagebox.showerror("Gagal", f"Gagal mereset: {exc}")
