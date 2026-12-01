# SleepCheck — Sistem Pakar Skrining Awal Gangguan Tidur

**SleepCheck** adalah aplikasi desktop berbasis **Python** dan **Tkinter** untuk skrining awal pola gejala gangguan tidur menggunakan metode **Forward Chaining** dan **Certainty Factor (CF)** dengan acuan kategori **ICSD-3** (*International Classification of Sleep Disorders, 3rd Edition*).

Aplikasi berjalan sepenuhnya secara **offline** (tanpa koneksi internet atau server eksternal), menyimpan riwayat skrining secara lokal, dan memisahkan secara tegas antara **basis pengetahuan (JSON)**, **mesin inferensi**, serta **antarmuka pengguna**.

> **Disclaimer:** Hasil dari aplikasi ini merupakan skrining awal berbasis aturan dan tingkat keyakinan sistem terhadap pola gejala, **bukan diagnosis medis**. Konsultasikan keluhan tidur Anda kepada dokter untuk pemeriksaan dan diagnosis yang sah.

---

## Fitur Utama

1. **Wizard Skrining Bertahap (7 Langkah)**
   - Memandu pengguna menjawab **21 pertanyaan gejala** (3 gejala per langkah) berdasarkan keluhan dalam 2 minggu terakhir.
   - Menggunakan skala keyakinan linguistik 6 tingkat:
     - `Tidak` (`0.0`)
     - `Tidak tahu` (`0.2`)
     - `Sedikit yakin` (`0.4`)
     - `Cukup yakin` (`0.6`)
     - `Yakin` (`0.8`)
     - `Sangat yakin` (`1.0`)
2. **Mesin Inferensi Forward Chaining + Certainty Factor**
   - Menghitung nilai keyakinan setiap gangguan secara independen.
   - Dilengkapi **kalibrasi ketidakpastian** (`min_gejala_yakin = 0.4`): jika seluruh gejala suatu gangguan hanya dijawab `Tidak tahu` (`0.2`) atau `Tidak` (`0.0`) tanpa satu pun gejala terkonfirmasi (`>= 0.4`), sistem tidak memicu indikasi palsu dan menampilkan status **Tidak diketahui (`0.00%`)**.
3. **Jejak Inferensi (Audit Trail)**
   - Menampilkan tabel rincian perhitungan per aturan yang aktif: `CF_user`, `MB`, `MD`, `CF_pakar`, `CF_rule`, hingga `CF gabung`.
4. **Ringkasan, Riwayat Lokal, & Ekspor Laporan**
   - Riwayat sesi tersimpan otomatis secara lokal (`%APPDATA%/SleepCheck/history.json`, maksimal 50 sesi terakhir).
   - Hasil skrining beserta rincian kalkulasi dapat diekspor ke berkas teks (`.txt`).
5. **Kelola Pakar (*Knowledge Acquisition Facility*) dengan Autentikasi**
   - Modul GUI untuk menambah gangguan baru, gejala baru/lama, dan bobot aturan (`MB`/`MD`) beserta validasi integritas otomatis tanpa mengubah kode program.
   - Dilindungi layar login pakar (`PakarLoginScreen`) dengan hashing `PBKDF2-HMAC-SHA256` (`100.000` iterasi), batas percobaan gagal (5 kali salah mengunci akses selama 30 detik), tombol **Kunci Akses (Logout)**, fitur **Ubah Kata Sandi**, serta **Reset ke Data Default**.
6. **Mode Demo Kasus A**
   - Menyediakan pengisian cepat dataset uji **Kasus A** langsung dari Beranda maupun Ringkasan untuk demonstrasi dan verifikasi perhitungan.

---

## Basis Pengetahuan & Metode Penalaran

### Daftar Gangguan Tidur (`assets/knowledge_base.json`)

| Kode | Nama Gangguan | Jumlah Aturan |
| :---: | :--- | :---: |
| **G1** | Insomnia | 4 |
| **G2** | Sleep Apnea Obstruktif | 5 |
| **G3** | Narkolepsi | 6 |
| **G4** | Restless Legs Syndrome | 3 |
| **G5** | Hipersomnia | 5 |
| **G6** | Gangguan Ritme Sirkadian | 3 |

Total bawaan: **6 gangguan**, **21 gejala** (`S01`–`S21` dalam kelompok `DURASI`, `KUALITAS`, `DAMPAK_SIANG`, `GERAKAN`, `JADWAL`), dan **26 aturan**.

### Rumus Certainty Factor

```text
CF_pakar  = MB - MD
CF_rule   = CF_user * CF_pakar
CF_gabung = CF_lama + CF_baru * (1 - CF_lama)
```

### Klasifikasi Tingkat Indikasi

| Level | Rentang CF Akhir | Keterangan |
| :--- | :---: | :--- |
| `TINGGI` | `>= 70%` | Indikasi kuat |
| `SEDANG` | `40% - 69.99%` | Indikasi sedang |
| `RENDAH` | `< 40%` (dengan gejala `>= 0.4`) | Indikasi lemah |
| `TIDAK_DIKETAHUI` | `0.00%` | Semua gejala terkait dijawab `Tidak tahu` / `Tidak` |
| `TIDAK_ADA` | `0.00%` | Tidak terdeteksi |

---

## Struktur Proyek

```text
sleepcheck/
├── main.py                         # Titik masuk aplikasi GUI
├── app/
│   ├── report.py                   # Generator ekspor laporan teks (.txt)
│   ├── data/
│   │   └── history.py              # Penyimpanan riwayat & pengaturan lokal (JSON)
│   ├── domain/
│   │   ├── auth.py                 # Autentikasi pakar (PBKDF2-HMAC-SHA256)
│   │   ├── engine.py               # Mesin inferensi Forward Chaining + CF
│   │   ├── knowledge.py            # Loader & validator basis pengetahuan
│   │   └── models.py               # Model data (Symptom, Disorder, Rule, ScreeningResult)
│   └── ui/
│       ├── app.py                  # Router layar utama SleepCheckApp
│       ├── theme.py                # Palet warna, tipografi, & helper DPI scaling
│       ├── widgets.py              # Komponen UI reusable (ScrollFrame, ScaleSelector, dll.)
│       ├── screens_core.py         # Onboarding, Home, About, Settings
│       ├── screens_flow.py         # Wizard, Review, Result, Trace, History
│       └── screens_admin.py        # PakarLoginScreen & ManageKBScreen (Kelola Pakar)
├── assets/
│   ├── knowledge_base.json         # Basis pengetahuan aktif
│   └── knowledge_base_backup.json  # Cadangan basis pengetahuan default
├── docs/
│   ├── LAPORAN_SINGKAT_SLEEPCHECK.md
│   └── Laporan_Singkat_SleepCheck.docx
├── tests/
│   ├── test_auth.py                # Unit test modul autentikasi pakar
│   ├── test_engine.py              # Unit test mesin inferensi & Kasus A
│   └── test_knowledge.py           # Unit test validasi KB & format laporan
└── tools/
    ├── calibrate.py                # Pembangun & kalibrator knowledge_base.json
    ├── demo_tambah_gangguan.py     # Simulasi penambahan gangguan baru (G7)
    ├── generate_word_report.py     # Generator laporan Word (.docx)
    └── smoke_ui.py                 # Smoke test otomatis seluruh layar UI
```

---

## Cara Menjalankan

### Prasyarat
- **Python 3.10+** (aplikasi utama dan seluruh unit test hanya memakai pustaka standar Python dan `tkinter`, tanpa paket eksternal).

### Menjalankan Aplikasi
Dari dalam folder `sleepcheck/`:

```bash
py main.py
```
*(atau `python main.py` pada sistem non-Windows/alias `python`)*

### Akses Modul Kelola Pakar
Saat membuka menu **Kelola Pakar**, gunakan kredensial bawaan berikut:
- **Username:** `pakar`
- **Kata sandi:** `pakar123`

> Setelah masuk, Anda dapat langsung mengganti kata sandi melalui panel **Keamanan Akun Pakar** di dalam layar **Kelola Pakar**.

---

## Pengujian & Utilitas

Jalankan perintah berikut dari dalam folder `sleepcheck/`:

```bash
# 1. Menjalankan seluruh unit test (31 pengujian)
py -m unittest discover -s tests -v

# 2. Menjalankan smoke test UI (membuka seluruh 25 layar otomatis)
py tools/smoke_ui.py

# 3. Memverifikasi kalibrasi Kasus A dan skenario "Tidak tahu"
py tools/calibrate.py

# 4. Simulasi independensi aturan saat menambah gangguan baru (G7)
py tools/demo_tambah_gangguan.py
```

### Hasil Verifikasi Acuan (Kasus A)
Dataset uji `caseA` menghasilkan skor terkalibrasi sebagai berikut:
- **G1 — Insomnia:** `90.79%` (*Indikasi kuat*)
- **G5 — Hipersomnia:** `63.82%` (*Indikasi sedang*)
- **G4 — Restless Legs Syndrome:** `54.28%` (*Indikasi sedang*)
- **G6 — Gangguan Ritme Sirkadian:** `54.24%` (*Indikasi sedang*)
- **G2 — Sleep Apnea Obstruktif:** `51.48%` (*Indikasi sedang*)
- **G3 — Narkolepsi:** `20.00%` (*Indikasi lemah*)

---

## Lisensi & Penggunaan Akademik

Proyek ini disusun untuk keperluan tugas proyek mata kuliah **Kecerdasan Buatan** dan terbuka untuk pengembangan lanjutan seperti validasi klinis bersama pakar tidur.
