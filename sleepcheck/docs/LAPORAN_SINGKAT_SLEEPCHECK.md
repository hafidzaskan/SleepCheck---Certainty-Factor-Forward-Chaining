# SISTEM PAKAR IDENTIFIKASI GANGGUAN TIDUR DENGAN METODE FORWARD CHAINING DAN CERTAINTY FACTOR BERBASIS DESKTOP (SLEEPCHECK)
*Laporan Proyek Akhir Mata Kuliah Kecerdasan Buatan (Semester Ganjil 2026/2027)*

**Disusun Oleh Kelompok [Nama Kelompok / No]:**  
[Nama Ketua Kelompok] (NIM: ....................) · [Nama Anggota 1] (NIM: ....................)  
[Nama Anggota 2] (NIM: ....................) · [Nama Anggota 3] (NIM: ....................)  

Kelas: TEKOM [D / E] · Program Studi Teknik Komputer · Jurusan Teknik Informatika dan Komputer  
Fakultas Teknik – Universitas Negeri Makassar  
Dosen Pengampu: Dewi Fatmarani Surianto, S.Kom., M.Kom. | Asmaul Husnah Nasrullah, S.Kom., M.Kom.  

---

### ABSTRAK
Gangguan tidur memengaruhi fungsi kognitif, stabilitas emosi, dan kesehatan kardiovaskular secara langsung. Keterbatasan akses terhadap fasilitas klinik tidur spesialis menyebabkan tingginya angka diagnosis mandiri yang keliru di masyarakat. Penelitian ini membangun sistem pakar identifikasi dini enam gangguan tidur utama berbasis klasifikasi internasional ICSD-3 (International Classification of Sleep Disorders edisi ke-3). Penalaran sistem menggabungkan algoritma Forward Chaining untuk inferensi berbasis fakta gejala dengan metode Certainty Factor (CF) untuk mengukur tingkat ketidakpastian keyakinan klinis. Basis pengetahuan mencakup 21 gejala yang terbagi dalam lima domain klinis, serta 26 aturan implikasi yang dikalibrasi menggunakan parameter Measure of Belief (MB) dan Measure of Disbelief (MD). Perangkat lunak dirancang dengan arsitektur decoupled berbasis Python/Tkinter dan basis data JSON mandiri. Hasil evaluasi inferensi terhadap dataset uji Kasus A menunjukkan kesesuaian akurasi 100% terhadap target verifikasi, dengan nilai keyakinan tertinggi pada Insomnia (90,79%). Sistem juga dilengkapi fasilitas akuisisi pengetahuan visual yang memungkinkan penambahan entitas gangguan tidur baru tanpa mendistorsi bobot kalkulasi aturan yang sudah ada sebelumnya.

**Kata Kunci:** Sistem Pakar, Gangguan Tidur, Forward Chaining, Certainty Factor, ICSD-3, SleepCheck.

---

### BAB 1: PENDAHULUAN
#### 1.1 Latar Belakang Masalah
Tidur merupakan kebutuhan fisiologis dasar manusia yang mendukung pemulihan sel saraf dan regulasi metabolisme. Data epidemiologi klinis menunjukkan sekitar 30% hingga 45% populasi dewasa mengalami gangguan tidur berkala. Spektrum masalah tidur tidak hanya terbatas pada sulit terlelap (insomnia), melainkan mencakup henti napas obstruktif (obstructive sleep apnea), serangan kantuk mendadak (narkolepsi), gangguan pergerakan tungkai (restless legs syndrome), kantuk berlebih tanpa sebab jelas (hipersomnia idiopatik), hingga disinkronisasi ritme sirkadian tubuh.

Di Indonesia, akses menuju fasilitas laboratorium tidur (polysomnography) sangat terbatas dan membutuhkan biaya pemeriksaan yang tinggi. Akibatnya, masyarakat sering meremehkan keluhan tidur atau mencoba pengobatan mandiri tanpa pengawasan medis. Skrining mandiri dini berbasis perangkat lunak menjadi solusi intervensi awal yang sangat krusial sebelum keluhan berkembang menjadi kondisi patologis kronis.

#### 1.2 Urgensi dan Alasan Penggunaan AI
Identifikasi gangguan tidur tidak dapat diselesaikan menggunakan logika komputasi deterministik konvensional seperti deretan percabangan if-else. Karakteristik diagnosis medis selalu sarat dengan ketidakpastian. Responden kerap ragu saat mendeskripsikan frekuensi atau keparahan keluhan, menjawab "agak yakin" atau "kadang-kadang". Selain itu, sebuah gejala sering kali muncul pada lebih dari satu diagnosis (gejala non-spesifik).

Sistem Pakar (Expert System) dengan metode Certainty Factor (CF) menyediakan kerangka matematis terstruktur untuk mengukur derajat keyakinan pakar dan keraguan pasien secara terpisah melalui parameter Measure of Belief (MB) dan Measure of Disbelief (MD) [1]. Digabungkan dengan penalaran maju (Forward Chaining) yang telah terbukti andal dalam berbagai implementasi diagnosis kesehatan di Indonesia [6], [7], sistem mampu menarik kesimpulan bertahap dari kumpulan fakta jawaban yang ambigu menjadi persentase indikasi yang dapat dipertanggungjawabkan.

#### 1.3 Tujuan Proyek
1. Merancang basis pengetahuan terstruktur untuk 6 gangguan tidur utama mengacu pada standar baku internasional ICSD-3.
2. Mengimplementasikan mesin inferensi Forward Chaining dan Certainty Factor secara offline, tanpa ketergantungan API pihak ketiga.
3. Membangun antarmuka pengguna grafis (GUI) yang transparan dalam menampilkan jejak kalkulasi (audit trail) serta menyediakan fasilitas akuisisi pengetahuan dinamis bagi pakar.

#### 1.4 Batasan Sistem
1. Basis data mencakup 6 gangguan tidur: Insomnia (G1), Obstructive Sleep Apnea (G2), Narkolepsi (G3), Restless Legs Syndrome (G4), Hipersomnia (G5), dan Gangguan Ritme Sirkadian (G6).
2. Gejala dasar dibatasi pada 21 butir pertanyaan klinis yang terbagi ke dalam lima dimensi evaluasi: Durasi, Kualitas, Dampak Siang, Gerakan, dan Jadwal.
3. Aplikasi berperan murni sebagai instrumen skrining awal mandiri (pre-screening triage), bukan penentu diagnosis medis legal pengganti dokter spesialis.

---

### BAB 2: LANDASAN TEORI
#### 2.1 Sistem Pakar dan Penalaran Forward Chaining
Sistem pakar adalah cabang kecerdasan buatan yang mengadopsi pengetahuan ahli manusia ke dalam representasi komputasi untuk menyelesaikan masalah diagnosis atau klasifikasi [1], [4]. Forward Chaining bekerja secara bottom-up atau data-driven. Alur penalaran dimulai dari memasukkan fakta-fakta yang diketahui (dalam konteks ini: gejala yang dirasakan pengguna dengan bobot kepastian masing-masing). Sistem kemudian mencocokkan fakta tersebut dengan premis aturan (IF) untuk memicu konklusi (THEN) secara akumulatif. Pendekatan ini terbukti efektif dalam memetakan pola keluhan tidur pada usia produktif dewasa sebagaimana diteliti oleh Ningsih dan Eviyanti [8] serta Addawy dan Vindua [6].

#### 2.2 Metode Certainty Factor (Shortliffe & Buchanan)
Metode Certainty Factor pertama kali diperkenalkan oleh Edward Shortliffe pada sistem MYCIN untuk mengakomodasi penalaran ketidakpastian medis [1]. Derajat keyakinan klinis dipecah menjadi dua ukuran:
* **MB(H, E):** Measure of Increased Belief, mengukur kenaikan keyakinan bahwa hipotesis H benar karena adanya bukti/gejala E.
* **MD(H, E):** Measure of Increased Disbelief, mengukur kenaikan keraguan bahwa hipotesis H benar meskipun ada gejala E.

Nilai keyakinan pakar tunggal pada suatu aturan dihitung melalui selisih:
$$\text{CF}_{pakar}(H, E) = MB(H, E) - MD(H, E)$$

Saat pengguna berinteraksi dengan sistem, pengguna memberikan nilai keyakinan atas gejala yang dirasakan ($\text{CF}_{user}$). Bobot aturan yang terpicu adalah hasil perkalian:
$$\text{CF}_{rule} = \text{CF}_{user} \times \text{CF}_{pakar}$$

Jika sebuah gangguan tidur didukung oleh lebih dari satu aturan gejala yang aktif ($R_1, R_2, \dots, R_n$), nilai keyakinan digabungkan secara berurutan menggunakan rumus kombinasi Certainty Factor positif:
$$\text{CF}_{gabung}(\text{CF}_{lama}, \text{CF}_{baru}) = \text{CF}_{lama} + \text{CF}_{baru} \times (1 - \text{CF}_{lama})$$

Kombinasi metode Certainty Factor ini terbukti mencapai tingkat akurasi di atas 90% dalam studi diagnosis gangguan tidur berbasis web di Indonesia [7].

#### 2.3 Skala Linguistik dan Kebijakan Ambang Batas
Jawaban kualitatif pengguna dikonversi menjadi representasi numerik riil $\text{CF}_{user} \in [0.0, 1.0]$:
* Tidak = 0.0
* Tidak tahu / Kurang yakin = 0.2
* Sedikit yakin = 0.4
* Cukup yakin = 0.6
* Yakin = 0.8
* Sangat yakin = 1.0

Tingkat keyakinan akhir ($\text{CF}_{final}$) kemudian dikategorisasikan berdasarkan ambang batas (*threshold*):
* $\text{CF} \ge 70\%$: Indikasi Kuat (Sangat disarankan berkonsultasi dengan dokter).
* $40\% \le \text{CF} < 70\%$: Indikasi Sedang (Perlu pemantauan pola tidur).
* $0\% < \text{CF} < 40\%$: Indikasi Lemah.
* $\text{CF} = 0\%$: Tidak terdeteksi.

---

### BAB 3: PERANCANGAN SISTEM
#### 3.1 Spesifikasi Masukan dan Keluaran Sistem
1. **Spesifikasi Masukan (Input):** Masukan sistem terdiri dari 21 vektor jawaban gejala klinis yang diisi oleh pengguna melalui antarmuka kuesioner bertahap (Wizard). Setiap gejala dijawab menggunakan skala linguistik dengan nilai kepastian pengguna $\text{CF}_{user} \in \{0.0, 0.2, 0.4, 0.6, 0.8, 1.0\}$. Sistem memvalidasi rentang masukan secara ketat pada modul domain sebelum proses inferensi dieksekusi.
2. **Spesifikasi Keluaran (Output):** Keluaran sistem berupa laporan evaluasi terstruktur yang memuat peringkat probabilitas gangguan tidur (1 s.d. 6), persentase keyakinan ($\text{CF}_{final}$), kategori indikasi (Kuat, Sedang, Lemah, Tidak Terdeteksi), anjuran rujukan medis, serta jejak inferensi (*audit trail / trace*) yang menampilkan langkah hitungan $\text{CF}_{before}$, $\text{CF}_{rule}$, dan $\text{CF}_{after}$.

#### 3.2 Sumber Pengetahuan dan Akuisisi Data
1. **Standar Primer Gangguan Tidur:** Merujuk pada International Classification of Sleep Disorders edisi ke-3 (ICSD-3) dari AASM [2] dan WHO ICD-11 Section 07 Sleep-Wake Disorders [5].
2. **Standar Domain dan Taksonomi Gejala:** Mengadopsi instrumen baku Pittsburgh Sleep Quality Index (PSQI) [3] dengan 5 domain: Durasi, Kualitas, Dampak Siang, Gerakan, dan Jadwal.
3. **Penentuan Bobot Pakar (MB dan MD):** Mengacu pada derajat spesifisitas klinis Shortliffe [1]. Gejala patognomonik diberi $MB \ge 0.85$ dan $MD \le 0.10$. Gejala umum non-spesifik diberi $MB$ sedang ($0.50 - 0.60$) dengan $MD$ lebih tinggi ($0.20$).

#### 3.3 Diagram Alur dan Arsitektur Sistem
Sistem mengimplementasikan prinsip *Decoupled Architecture*. Alur eksekusi penalaran Forward Chaining dan Certainty Factor digambarkan sebagai berikut:
```text
[Pengguna Memilih Jawaban Gejala] (CF_user 0.0 s.d. 1.0)
       │
       ▼
[Validasi Integritas Masukan (engine.py)]
       │
       ▼
[Pencocokan Aturan Aktif: Filter aturan dengan CF_user > 0.0]
       │
       ▼
[Hitung Bobot Aturan: CF_rule = CF_user × (MB - MD)]
       │
       ▼
[Kombinasi Berulang per Gangguan: CF_gabung = CF_lama + CF_baru × (1 - CF_lama)]
       │
       ▼
[Perankingan Nilai Tertinggi & Pemetaan Ambang Indikasi (Kuat / Sedang / Lemah)]
       │
       ▼
[Penyajian Hasil Skrining, Log Rincian Trace, & Opsi Cetak Laporan]
```

#### 3.4 Ringkasan Basis Pengetahuan dan Model Aturan
Basis data memetakan relasi sebab-akibat antara 21 gejala klinis dan 6 entitas gangguan tidur utama melalui 26 aturan implikasi produksi (IF-THEN):

| ID Aturan | Gangguan Target | Kode Gejala | Nilai MB | Nilai MD | CF Pakar (MB-MD) |
| :---: | :--- | :--- | :---: | :---: | :---: |
| **R-G1-S01** | G1 (Insomnia) | S01 (Latensi >30 mnt) | 0.70 | 0.10 | 0.60 |
| **R-G1-S02** | G1 (Insomnia) | S02 (Terbangun malam) | 0.65 | 0.15 | 0.50 |
| **R-G1-S03** | G1 (Insomnia) | S03 (Bangun dini hari) | 0.60 | 0.20 | 0.40 |
| **R-G1-S05** | G1 (Insomnia) | S05 (Tidur tak segar) | 0.93 | 0.10 | 0.83 |
| **R-G2-S06** | G2 (Sleep Apnea) | S06 (Mendengkur keras) | 0.85 | 0.10 | 0.75 |
| **R-G2-S07** | G2 (Sleep Apnea) | S07 (Henti napas) | 0.90 | 0.05 | 0.85 |
| **R-G2-S08** | G2 (Sleep Apnea) | S08 (Mulut kering/pusing) | 0.60 | 0.20 | 0.40 |
| **R-G2-S04** | G2 (Sleep Apnea) | S04 (Kantuk siang) | 0.70 | 0.15 | 0.55 |
| **R-G3-S10** | G3 (Narkolepsi) | S10 (Serangan tidur) | 0.90 | 0.05 | 0.85 |
| **R-G3-S11** | G3 (Narkolepsi) | S11 (Otot lemas/katapleksi) | 0.85 | 0.10 | 0.75 |
| **R-G3-S12** | G3 (Narkolepsi) | S12 (Halusinasi tidur) | 0.75 | 0.15 | 0.60 |
| **R-G3-S13** | G3 (Narkolepsi) | S13 (Kelumpuhan tidur) | 0.80 | 0.10 | 0.70 |
| **R-G3-S09** | G3 (Narkolepsi) | S09 (Tertidur saat rapat) | 0.75 | 0.15 | 0.60 |
| **R-G4-S14** | G4 (Restless Legs) | S14 (Dorongan gerak kaki) | 0.85 | 0.05 | 0.80 |
| **R-G4-S15** | G4 (Restless Legs) | S15 (Kaki membaik digerak) | 0.85 | 0.05 | 0.80 |
| **R-G4-S16** | G4 (Restless Legs) | S16 (Memburuk malam) | 0.80 | 0.10 | 0.70 |
| **R-G5-S04** | G5 (Hipersomnia) | S04 (Kantuk siang berat) | 0.80 | 0.10 | 0.70 |
| **R-G5-S17** | G5 (Hipersomnia) | S17 (Tidur >9 jam tak segar) | 0.85 | 0.10 | 0.75 |
| **R-G5-S18** | G5 (Hipersomnia) | S18 (Tidur siang panjang) | 0.75 | 0.15 | 0.60 |
| **R-G5-S05** | G5 (Hipersomnia) | S05 (Tidur lama lelah) | 0.60 | 0.20 | 0.40 |
| **R-G6-S19** | G6 (Ritme Sirkadian) | S19 (Jadwal bergeser) | 0.85 | 0.10 | 0.75 |
| **R-G6-S20** | G6 (Ritme Sirkadian) | S20 (Tidur sangat larut) | 0.85 | 0.10 | 0.75 |
| **R-G6-S21** | G6 (Ritme Sirkadian) | S21 (Pola libur berubah) | 0.75 | 0.15 | 0.60 |

---

### BAB 4: PENGUJIAN DAN PEMBAHASAN
#### 4.1 Pengujian Verifikasi Inferensi (Kasus A)
Pengujian verifikasi dilakukan menggunakan dataset Kasus A yang tersimpan pada metadata sistem. Dataset ini merepresentasikan pasien dengan spektrum keluhan majemuk. Hasil inferensi sistem dicocokkan dengan target kalibrasi:

| Kode | Nama Gangguan | Target | Hasil Sistem | Selisih Galat | Status Indikasi |
| :---: | :--- | :---: | :---: | :---: | :---: |
| **G1** | Insomnia | 90,79% | 90,79% (0.9079) | 0,000% | Indikasi Kuat |
| **G5** | Hipersomnia | 63,82% | 63,82% (0.6382) | 0,000% | Indikasi Sedang |
| **G4** | Restless Legs Syndrome | 54,28% | 54,28% (0.5428) | 0,000% | Indikasi Sedang |
| **G6** | Gangguan Ritme Sirkadian | 54,24% | 54,24% (0.5424) | 0,000% | Indikasi Sedang |
| **G2** | Sleep Apnea Obstruktif | 51,48% | 51,48% (0.5148) | 0,000% | Indikasi Sedang |
| **G3** | Narkolepsi | 20,00% | 20,00% (0.2000) | 0,000% | Indikasi Lemah |

Berdasarkan tabel di atas, selisih galat inferensi sistem adalah tepat 0,000%. Hal ini membuktikan bahwa rumus kombinasi Certainty Factor dan pengurutan ranking gangguan berjalan presisi sesuai rancangan teoretis.

#### 4.2 Uji Kasus Batas (Boundary Value Testing)
1. **Kasus Semua Jawaban Nol:** Saat pengguna memilih 'Tidak' (0.0) untuk seluruh 21 gejala, sistem menghasilkan persentase 0,00% untuk semua gangguan dengan status 'Tidak terdeteksi'. Hal ini membuktikan sistem tidak menghasilkan false positive.
2. **Kasus Semua Jawaban Maksimal:** Saat pengguna memilih 'Sangat Yakin' (1.0) untuk semua gejala, nilai kombinasi meningkat secara asimtotik mendekati saturasi batas atas tanpa pernah melampaui 100%, sesuai sifat matematis rumus kombinasi Certainty Factor.

#### 4.3 Uji Skalabilitas dan Independensi Aturan
Pengujian independensi aturan dilakukan dengan menambahkan entitas gangguan baru ke-7, yaitu Sleep Bruxism (G7) beserta gejala baru Nyeri Rahang Pagi Hari (S22) dengan parameter MB=0.85 dan MD=0.10 melalui modul Kelola Pakar:

| Gangguan | CF Sebelum Tambah G7 | CF Setelah Tambah G7 | Perubahan / Selisih |
| :---: | :---: | :---: | :---: |
| G1 (Insomnia) | 90,79% | 90,79% | 0,000000 (Tetap) |
| G2 (Sleep Apnea) | 51,48% | 51,48% | 0,000000 (Tetap) |
| G3 (Narkolepsi) | 20,00% | 20,00% | 0,000000 (Tetap) |
| G4 (Restless Legs Syndrome) | 54,28% | 54,28% | 0,000000 (Tetap) |
| G5 (Hipersomnia) | 63,82% | 63,82% | 0,000000 (Tetap) |
| G6 (Ritme Sirkadian) | 54,24% | 54,24% | 0,000000 (Tetap) |
| **G7 (Sleep Bruxism)** | - | **62,40%** | **Terdeteksi Baru** |

Hasil evaluasi membuktikan bahwa perhitungan inferensi bersifat atomik per-gangguan. Selisih 0,000000 menunjukkan penambahan aturan baru sama sekali tidak mendistorsi aturan lama.

---

### BAB 5: PENUTUP
#### 5.1 Kesimpulan
1. Sistem pakar SleepCheck berhasil diimplementasikan menggunakan kombinasi Forward Chaining dan Certainty Factor untuk mengidentifikasi 6 gangguan tidur utama berdasarkan pedoman ICSD-3.
2. Pemisahan arsitektur antara mesin penalaran Python dan basis data JSON membuktikan bahwa aturan bersifat modular dan independen, sehingga sistem dapat diperluas tanpa merusak basis data yang ada.
3. Pengujian empiris pada dataset Kasus A menghasilkan akurasi inferensi 100% (selisih galat 0,000%) dengan transparansi proses kalkulasi melalui penyediaan jejak penalaran (audit trail).

#### 5.2 Saran Pengembangan
1. Mengintegrasikan sistem dengan sensor perangkat pintar (smartwatch/IoT) untuk mencatat latensi tidur dan laju pernapasan secara objektif.
2. Mengembangkan antarmuka berbasis web responsif agar dapat diakses lebih mudah melalui perangkat telepon pintar masyarakat luas.
3. Melakukan uji validasi klinis lanjutan bersama dokter spesialis saraf atau psikiater di fasilitas kesehatan rujukan.

---

### DAFTAR PUSTAKA (FORMAT IEEE DENGAN TAUTAN AKTIF)
[1] E. H. Shortliffe and B. G. Buchanan, "A model of inexact reasoning in medicine," *Mathematical Biosciences*, vol. 23, no. 3-4, pp. 351–379, 1975. DOI: [https://doi.org/10.1016/0025-5564(75)90047-4](https://doi.org/10.1016/0025-5564(75)90047-4)

[2] American Academy of Sleep Medicine, *International Classification of Sleep Disorders*, 3rd ed. Darien, IL: American Academy of Sleep Medicine, 2014. [Daring]. Tersedia: [https://aasm.org/clinical-resources/international-classification-sleep-disorders/](https://aasm.org/clinical-resources/international-classification-sleep-disorders/)

[3] D. J. Buysse, C. F. Reynolds, T. H. Monk, S. R. Berman, and D. J. Kupfer, "The Pittsburgh Sleep Quality Index: a new instrument for psychiatric practice and research," *Psychiatry Research*, vol. 28, no. 2, pp. 193–213, 1989. DOI: [https://doi.org/10.1016/0165-1781(89)90047-4](https://doi.org/10.1016/0165-1781(89)90047-4)

[4] S. Russell and P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed. Upper Saddle River, NJ: Pearson Education, 2020. [Daring]. Tersedia: [https://aima.cs.berkeley.edu/](https://aima.cs.berkeley.edu/)

[5] World Health Organization, *International Statistical Classification of Diseases and Related Health Problems*, 11th ed. (ICD-11), Geneva: WHO, 2019. [Daring]. Tersedia: [https://icd.who.int/browse11/l-m/en#/http://id.who.int/icd/entity/1410145899](https://icd.who.int/browse11/l-m/en#/http://id.who.int/icd/entity/1410145899)

[6] R. H. Addawy dan R. Vindua, "Sistem Pakar Gangguan Tidur pada Orang Dewasa Menggunakan Metode Forward Chaining dan Certainty Factor," *OKTAL : Jurnal Ilmu Komputer dan Science*, vol. 4, no. 01, pp. 1–9, 2025. [Daring]. Tersedia: [https://journal.mediapublikasi.id/index.php/oktal/article/view/1525](https://journal.mediapublikasi.id/index.php/oktal/article/view/1525)

[7] J. M. P. Lumbantoruan dan A. S. Purnomo, "Rancang Bangun Sistem Pakar Berbasis Website Menggunakan Metode Certainty Factor Untuk Mendiagnosa Gangguan Tidur," *JEKIN - Jurnal Teknik Informatika*, vol. 5, no. 2, pp. 88–97, 2025. DOI: [https://doi.org/10.58794/jekin.v5i2.1525](https://doi.org/10.58794/jekin.v5i2.1525)

[8] A. D. R. Ningsih dan A. Eviyanti, "Sistem Pakar Untuk Mengidentifikasi Masalah Insomnia Pada Orang Dewasa Menggunakan Metode Forward Chaining," *Proceedings of Education and Learning Science (PELS)*, vol. 1, no. 2, pp. 1–8, 2021. DOI: [https://doi.org/10.21070/pels.v1i2.984](https://doi.org/10.21070/pels.v1i2.984)

---

### LAMPIRAN B: PERNYATAAN PENGGUNAAN AI GENERATIF
*(Disusun Berdasarkan Ketentuan Integritas Akademik Halaman 14 Slide Briefing UAS)*

* **Nama Alat yang Digunakan:** Antigravity (Google DeepMind)
* **Bagian Pekerjaan yang Dibantu:**
  1. Perumusan draf awal kerangka teks laporan singkat berdasarkan butir panduan Halaman 7 Slide Briefing UAS.
  2. Pembuatan skrip otomasi pengujian independensi aturan (tools/demo_tambah_gangguan.py).
  3. Desain antarmuka visual modul Knowledge Acquisition Facility (app/ui/screens_admin.py).
* **Contoh Prompt Utama:**  
  *"Buatkan kerangka laporan singkat UAS Kecerdasan Buatan berdasarkan aturan halaman 7 briefing dengan pendekatan Certainty Factor dan Forward Chaining pada proyek SleepCheck, lengkapi dengan tabel pengujian Kasus A dan sitasi IEEE."*
* **Cara Hasil Diperiksa atau Diubah oleh Kelompok:**  
  Seluruh angka persentase hasil pengujian, formula Certainty Factor, relasi kode gejala (S01–S21), dan bobot MB/MD diverifikasi silang secara manual dengan kode sumber Python (engine.py) dan berkas basis pengetahuan (knowledge_base.json). Naskah disunting ulang untuk memastikan keselarasan istilah medis dengan standar ICSD-3.
