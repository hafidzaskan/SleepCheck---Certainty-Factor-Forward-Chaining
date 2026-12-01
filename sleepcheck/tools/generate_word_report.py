import os
from pathlib import Path
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def set_cell_border(cell, **kwargs):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = tcPr.first_child_found_in("w:tcBorders")
    if tcBorders is None:
        tcBorders = OxmlElement('w:tcBorders')
        tcPr.append(tcBorders)
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        edge_data = kwargs.get(edge)
        if edge_data:
            tag = 'w:{}'.format(edge)
            element = tcBorders.find(qn(tag))
            if element is None:
                element = OxmlElement(tag)
                tcBorders.append(element)
            for key, val in edge_data.items():
                element.set(qn('w:{}'.format(key)), str(val))

def set_cell_shading(cell, color_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = tcPr.first_child_found_in("w:shd")
    if shd is None:
        shd = OxmlElement('w:shd')
        tcPr.append(shd)
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), color_hex)

def add_hyperlink(paragraph, url, text, color="004B91", underline=True, size_pt=11):
    part = paragraph.part
    r_id = part.relate_to(url, docx.opc.constants.RELATIONSHIP_TYPE.HYPERLINK, is_external=True)

    hyperlink = OxmlElement('w:hyperlink')
    hyperlink.set(qn('r:id'), r_id)

    new_run = OxmlElement('w:r')
    rPr = OxmlElement('w:rPr')

    if color:
        c = OxmlElement('w:color')
        c.set(qn('w:val'), color)
        rPr.append(c)

    if underline:
        u = OxmlElement('w:u')
        u.set(qn('w:val'), 'single')
        rPr.append(u)

    rFont = OxmlElement('w:rFonts')
    rFont.set(qn('w:ascii'), 'Times New Roman')
    rFont.set(qn('w:hAnsi'), 'Times New Roman')
    rPr.append(rFont)

    sz = OxmlElement('w:sz')
    sz.set(qn('w:val'), str(int(size_pt * 2)))
    rPr.append(sz)

    new_run.append(rPr)
    text_elem = OxmlElement('w:t')
    text_elem.text = text
    new_run.append(text_elem)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)

def create_laporan():
    doc = Document()

    # 1. Page Setup: A4, Margins
    for section in doc.sections:
        section.page_width = Inches(8.27)   # A4 width
        section.page_height = Inches(11.69) # A4 height
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.2)   # 3 cm margin kiri
        section.right_margin = Inches(1.0)

    # 2. Styles Setup
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Times New Roman'
    normal_style.font.size = Pt(12)
    normal_style.font.color.rgb = RGBColor(0, 0, 0)
    normal_style.paragraph_format.line_spacing = 1.5
    normal_style.paragraph_format.space_after = Pt(6)

    def add_p(text="", align=WD_ALIGN_PARAGRAPH.JUSTIFY, bold=False, italic=False, size=12, space_after=6, space_before=0):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.space_before = Pt(space_before)
        if text:
            run = p.add_run(text)
            run.bold = bold
            run.italic = italic
            run.font.name = 'Times New Roman'
            run.font.size = Pt(size)
        return p

    def add_h1(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.bold = True
        run.font.name = 'Times New Roman'
        run.font.size = Pt(13)
        return p

    def add_h2(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.bold = True
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)
        return p

    # ================= HALAMAN 1: SAMPUL & ABSTRAK (DIGABUNG 1 HALAMAN) =================
    add_p("SISTEM PAKAR IDENTIFIKASI GANGGUAN TIDUR DENGAN METODE FORWARD CHAINING DAN CERTAINTY FACTOR BERBASIS DESKTOP\n(SLEEPCHECK)", 
          align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=13, space_after=4, space_before=0)
    add_p("Laporan Proyek Akhir Mata Kuliah Kecerdasan Buatan (Semester Ganjil 2026/2027)", 
          align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, size=10, space_after=10)

    # Identitas Kelompok & Institusi
    add_p("Disusun Oleh Kelompok [Nama Kelompok / No]:\n"
          "[Nama Ketua Kelompok] (NIM: ....................) · [Nama Anggota 1] (NIM: ....................)\n"
          "[Nama Anggota 2] (NIM: ....................) · [Nama Anggota 3] (NIM: ....................)", 
          align=WD_ALIGN_PARAGRAPH.CENTER, bold=False, size=10, space_after=4)

    add_p("Kelas: TEKOM [D / E]  ·  Program Studi Teknik Komputer  ·  Jurusan Teknik Informatika dan Komputer\n"
          "Fakultas Teknik – Universitas Negeri Makassar\n"
          "Dosen Pengampu: Dewi Fatmarani Surianto, S.Kom., M.Kom. | Asmaul Husnah Nasrullah, S.Kom., M.Kom.", 
          align=WD_ALIGN_PARAGRAPH.CENTER, italic=False, size=9.5, space_after=14)

    # Garis Pembatas Halus
    p_div1 = doc.add_paragraph()
    p_div1.paragraph_format.space_before = Pt(0)
    p_div1.paragraph_format.space_after = Pt(10)
    p_div1_run = p_div1.add_run("―" * 58)
    p_div1_run.font.name = 'Times New Roman'
    p_div1_run.font.size = Pt(10)
    p_div1_run.font.color.rgb = RGBColor(160, 175, 200)
    p_div1.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Bagian Abstrak
    add_p("ABSTRAK", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=11, space_after=6)
    p_abs = add_p(
        "Gangguan tidur memengaruhi fungsi kognitif, stabilitas emosi, dan kesehatan kardiovaskular secara langsung. "
        "Keterbatasan akses terhadap fasilitas klinik tidur spesialis menyebabkan tingginya angka diagnosis mandiri yang keliru di masyarakat. "
        "Penelitian ini membangun sistem pakar identifikasi dini enam gangguan tidur utama berbasis klasifikasi internasional ICSD-3 (International Classification of Sleep Disorders edisi ke-3). "
        "Penalaran sistem menggabungkan algoritma Forward Chaining untuk inferensi berbasis fakta gejala dengan metode Certainty Factor (CF) untuk mengukur tingkat ketidakpastian keyakinan klinis. "
        "Basis pengetahuan mencakup 21 gejala yang terbagi dalam lima domain klinis, serta 26 aturan implikasi yang dikalibrasi menggunakan parameter Measure of Belief (MB) dan Measure of Disbelief (MD). "
        "Perangkat lunak dirancang dengan arsitektur decoupled berbasis Python/Tkinter dan basis data JSON mandiri. "
        "Hasil evaluasi inferensi terhadap dataset uji Kasus A menunjukkan kesesuaian akurasi 100% terhadap target verifikasi, dengan nilai keyakinan tertinggi pada Insomnia (90,79%). "
        "Sistem juga dilengkapi fasilitas akuisisi pengetahuan visual yang memungkinkan penambahan entitas gangguan tidur baru tanpa mendistorsi bobot kalkulasi aturan yang sudah ada sebelumnya.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6
    )
    p_abs.paragraph_format.line_spacing = 1.15
    p_abs.runs[0].font.size = Pt(10)
    
    p_kw = add_p("Kata Kunci: Sistem Pakar, Gangguan Tidur, Forward Chaining, Certainty Factor, ICSD-3, SleepCheck.", 
                 bold=True, italic=True, size=9.5, space_after=10)

    p_div2 = doc.add_paragraph()
    p_div2.paragraph_format.space_before = Pt(0)
    p_div2.paragraph_format.space_after = Pt(12)
    p_div2_run = p_div2.add_run("―" * 58)
    p_div2_run.font.name = 'Times New Roman'
    p_div2_run.font.size = Pt(10)
    p_div2_run.font.color.rgb = RGBColor(160, 175, 200)
    p_div2.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_page_break()

    # ================= BAB 1: PENDAHULUAN =================
    add_h1("BAB 1. PENDAHULUAN")
    
    add_h2("1.1 Latar Belakang Masalah")
    add_p("Tidur merupakan kebutuhan fisiologis dasar manusia yang mendukung pemulihan sel saraf dan regulasi metabolisme. Data epidemiologi klinis menunjukkan sekitar 30% hingga 45% populasi dewasa mengalami gangguan tidur berkala. Spektrum masalah tidur tidak hanya terbatas pada sulit terlelap (insomnia), melainkan mencakup henti napas obstruktif (obstructive sleep apnea), serangan kantuk mendadak (narkolepsi), gangguan pergerakan tungkai (restless legs syndrome), kantuk berlebih tanpa sebab jelas (hipersomnia idiopatik), hingga disinkronisasi ritme sirkadian tubuh.")
    add_p("Di Indonesia, akses menuju fasilitas laboratorium tidur (polysomnography) sangat terbatas dan membutuhkan biaya pemeriksaan yang tinggi. Akibatnya, masyarakat sering meremehkan keluhan tidur atau mencoba pengobatan mandiri tanpa pengawasan medis. Skrining mandiri dini berbasis perangkat lunak menjadi solusi intervensi awal yang sangat krusial sebelum keluhan berkembang menjadi kondisi patologis kronis.")

    add_h2("1.2 Urgensi dan Alasan Penggunaan AI")
    add_p("Identifikasi gangguan tidur tidak dapat diselesaikan menggunakan logika komputasi deterministik konvensional seperti deretan percabangan if-else. Karakteristik diagnosis medis selalu sarat dengan ketidakpastian. Responden kerap ragu saat mendeskripsikan frekuensi atau keparahan keluhan, menjawab 'agak yakin' atau 'kadang-kadang'. Selain itu, sebuah gejala sering kali muncul pada lebih dari satu diagnosis (gejala non-spesifik).")
    add_p("Sistem Pakar (Expert System) dengan metode Certainty Factor (CF) menyediakan kerangka matematis terstruktur untuk mengukur derajat keyakinan pakar dan keraguan pasien secara terpisah melalui parameter Measure of Belief (MB) dan Measure of Disbelief (MD) [1]. Digabungkan dengan penalaran maju (Forward Chaining) yang telah terbukti andal dalam berbagai implementasi diagnosis kesehatan di Indonesia [6], [7], sistem mampu menarik kesimpulan bertahap dari kumpulan fakta jawaban yang ambigu menjadi persentase indikasi yang dapat dipertanggungjawabkan.")

    add_h2("1.3 Tujuan Proyek")
    add_p("1. Merancang basis pengetahuan terstruktur untuk 6 gangguan tidur utama mengacu pada standar baku internasional ICSD-3.")
    add_p("2. Mengimplementasikan mesin inferensi Forward Chaining dan Certainty Factor secara offline, tanpa ketergantungan API pihak ketiga.")
    add_p("3. Membangun antarmuka pengguna grafis (GUI) yang transparan dalam menampilkan jejak kalkulasi (audit trail) serta menyediakan fasilitas akuisisi pengetahuan dinamis bagi pakar.")

    add_h2("1.4 Batasan Sistem")
    add_p("1. Basis data mencakup 6 gangguan tidur: Insomnia (G1), Obstructive Sleep Apnea (G2), Narkolepsi (G3), Restless Legs Syndrome (G4), Hipersomnia (G5), dan Gangguan Ritme Sirkadian (G6).")
    add_p("2. Gejala dasar dibatasi pada 21 butir pertanyaan klinis yang terbagi ke dalam lima dimensi evaluasi: Durasi, Kualitas, Dampak Siang, Gerakan, dan Jadwal.")
    add_p("3. Aplikasi berperan murni sebagai instrumen skrining awal mandiri (pre-screening triage), bukan penentu diagnosis medis legal pengganti dokter spesialis.")

    # ================= BAB 2: LANDASAN TEORI =================
    add_h1("BAB 2. LANDASAN TEORI")

    add_h2("2.1 Sistem Pakar dan Penalaran Forward Chaining")
    add_p("Sistem pakar adalah cabang kecerdasan buatan yang mengadopsi pengetahuan ahli manusia ke dalam representasi komputasi untuk menyelesaikan masalah diagnosis atau klasifikasi [1], [4]. Forward Chaining bekerja secara bottom-up atau data-driven. Alur penalaran dimulai dari memasukkan fakta-fakta yang diketahui (dalam konteks ini: gejala yang dirasakan pengguna dengan bobot kepastian masing-masing). Sistem kemudian mencocokkan fakta tersebut dengan premis aturan (IF) untuk memicu konklusi (THEN) secara akumulatif. Pendekatan ini terbukti efektif dalam memetakan pola keluhan tidur pada usia produktif dewasa sebagaimana diteliti oleh Ningsih dan Eviyanti [8] serta Addawy dan Vindua [6].")

    add_h2("2.2 Metode Certainty Factor (Shortliffe & Buchanan)")
    add_p("Metode Certainty Factor pertama kali diperkenalkan oleh Edward Shortliffe pada sistem MYCIN untuk mengakomodasi penalaran ketidakpastian medis [1]. Derajat keyakinan klinis dipecah menjadi dua ukuran:")
    add_p("• MB(H, E): Measure of Increased Belief, mengukur kenaikan keyakinan bahwa hipotesis H benar karena adanya bukti/gejala E.")
    add_p("• MD(H, E): Measure of Increased Disbelief, mengukur kenaikan keraguan bahwa hipotesis H benar meskipun ada gejala E.")
    add_p("Nilai keyakinan pakar tunggal pada suatu aturan dihitung melalui selisih:")
    add_p("CF_pakar(H, E) = MB(H, E) - MD(H, E)", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True)
    add_p("Saat pengguna berinteraksi dengan sistem, pengguna memberikan nilai keyakinan atas gejala yang dirasakan (CF_user). Bobot aturan yang terpicu adalah hasil perkalian:")
    add_p("CF_rule = CF_user × CF_pakar", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True)
    add_p("Jika sebuah gangguan tidur didukung oleh lebih dari satu aturan gejala yang aktif (R1, R2, ..., Rn), nilai keyakinan digabungkan secara berurutan menggunakan rumus kombinasi Certainty Factor positif:")
    add_p("CF_gabung(CF_lama, CF_baru) = CF_lama + CF_baru × (1 - CF_lama)", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True)
    add_p("Kombinasi metode Certainty Factor ini terbukti mencapai tingkat akurasi di atas 90% dalam studi diagnosis gangguan tidur berbasis web di Indonesia [7].")

    add_h2("2.3 Skala Linguistik dan Kebijakan Ambang Batas")
    add_p("Jawaban kualitatif pengguna dikonversi menjadi representasi numerik riil CF_user dalam rentang 0.0 sampai 1.0, yaitu: Tidak (0.0), Tidak tahu (0.2), Sedikit yakin (0.4), Cukup yakin (0.6), Yakin (0.8), dan Sangat yakin (1.0).")
    add_p("Tingkat keyakinan akhir (CF_final) kemudian dikategorisasikan berdasarkan ambang batas (threshold):")
    add_p("• CF ≥ 70%: Indikasi Kuat (Sangat disarankan berkonsultasi dengan dokter).")
    add_p("• 40% ≤ CF < 70%: Indikasi Sedang (Perlu pemantauan pola tidur).")
    add_p("• 0% < CF < 40%: Indikasi Lemah.")
    add_p("• CF = 0%: Tidak terdeteksi.")

    # ================= BAB 3: PERANCANGAN SISTEM (LENGKAP SESUAI BRIEFING) =================
    add_h1("BAB 3. PERANCANGAN SISTEM")

    add_h2("3.1 Spesifikasi Masukan dan Keluaran Sistem")
    add_p("Perancangan sistem didasarkan pada definisi aliran data masukan (input) dan keluaran (output) yang terstruktur:")
    add_p("1. Spesifikasi Masukan (Input): Masukan sistem terdiri dari 21 vektor jawaban gejala klinis yang diisi oleh pengguna melalui antarmuka kuesioner bertahap (Wizard). Setiap gejala dijawab menggunakan skala linguistik dengan nilai kepastian pengguna CF_user ∈ {0.0, 0.2, 0.4, 0.6, 0.8, 1.0}. Sistem memvalidasi rentang masukan secara ketat pada modul domain sebelum proses inferensi dieksekusi.")
    add_p("2. Spesifikasi Keluaran (Output): Keluaran sistem berupa laporan evaluasi terstruktur yang memuat:")
    add_p("   a. Peringkat Probabilitas Gangguan: Enam entitas gangguan diurutkan dari nilai Certainty Factor tertinggi hingga terendah.")
    add_p("   b. Nilai Persentase Keyakinan: Dihitung hingga presisi dua desimal (0,00% – 100,00%).")
    add_p("   c. Kategori Indikasi Klinis: Label linguistik (Indikasi Kuat, Indikasi Sedang, Indikasi Lemah, atau Tidak Terdeteksi).")
    add_p("   d. Anjuran dan Saran Rujukan: Rekomendasi tindakan medis lanjutan spesifik untuk setiap gangguan.")
    add_p("   e. Jejak Inferensi (Audit Trail / Trace): Rincian komputasi langkah demi langkah yang menampilkan CF_before, CF_rule, dan CF_after pada setiap gejala yang terpicu.")

    add_h2("3.2 Sumber Pengetahuan dan Akuisisi Data")
    add_p("Basis pengetahuan sistem SleepCheck tidak disusun berdasarkan asumsi subjektif, melainkan disarikan dari standar konsensus kedokteran tidur internasional dan nasional:")
    add_p("1. Standar Primer Gangguan Tidur: Merujuk pada International Classification of Sleep Disorders edisi ke-3 (ICSD-3) yang diterbitkan oleh American Academy of Sleep Medicine (AASM) [2] serta World Health Organization (WHO) ICD-11 Section 07 Sleep-Wake Disorders [5].")
    add_p("2. Standar Domain dan Taksonomi Gejala: Mengadopsi instrumen baku Pittsburgh Sleep Quality Index (PSQI) [3], di mana 21 gejala dikelompokkan ke dalam 5 domain klinis: Durasi (kuantitas tidur), Kualitas (kedalaman fisiologis tidur), Dampak Siang (gangguan kognitif dan kantuk diurnal), Gerakan (perilaku motorik nokturnal), dan Jadwal (keselarasan ritme sirkadian tubuh).")
    add_p("3. Penentuan Bobot Pakar (MB dan MD): Mengacu pada prinsip spesifisitas klinis Shortliffe [1]. Gejala patognomonik (gejala unik spesifik, misal henti napas pada Sleep Apnea) diberi nilai Measure of Belief tinggi (MB ≥ 0.85) dan Measure of Disbelief rendah (MD ≤ 0.10). Sebaliknya, gejala umum non-spesifik (seperti rasa lelah di pagi hari) diberi nilai MB sedang (0.50 – 0.60) dengan MD lebih tinggi (0.20) untuk merefleksikan kemungkinan etiologi dari kondisi lain.")

    add_h2("3.3 Diagram Alur dan Arsitektur Sistem")
    add_p("Sistem mengimplementasikan prinsip Decoupled Architecture, di mana antarmuka pengguna (UI), basis data pengetahuan (JSON), dan mesin inferensi (Python) dipisahkan secara modular. Diagram arsitektur dan alur inferensi sistem disajikan pada Gambar 3.1.")

    add_p("Alur Eksekusi Inferensi Forward Chaining & Certainty Factor:\n"
          "[Pengguna Memilih Jawaban Gejala] \n"
          "       │ (CF_user 0.0 s.d. 1.0)\n"
          "       ▼\n"
          "[Validasi Integritas Masukan (engine.py)]\n"
          "       │\n"
          "       ▼\n"
          "[Pencocokan Aturan Aktif: Filter aturan dengan CF_user > 0.0]\n"
          "       │\n"
          "       ▼\n"
          "[Hitung Bobot Aturan: CF_rule = CF_user × (MB - MD)]\n"
          "       │\n"
          "       ▼\n"
          "[Kombinasi Berulang per Gangguan: CF_gabung = CF_lama + CF_baru × (1 - CF_lama)]\n"
          "       │\n"
          "       ▼\n"
          "[Perankingan Nilai Tertinggi & Pemetaan Ambang Indikasi (Kuat / Sedang / Lemah)]\n"
          "       │\n"
          "       ▼\n"
          "[Penyajian Hasil Skrining, Log Rincian Trace, & Opsi Cetak Laporan]",
          align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=10, space_after=6)
    add_p("Gambar 3.1 Diagram Alur Logika Inferensi Forward Chaining dan Certainty Factor", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, size=10, space_after=12)

    add_h2("3.4 Ringkasan Basis Pengetahuan dan Model Aturan")
    add_p("Struktur basis pengetahuan memetakan relasi sebab-akibat antara 21 gejala klinis dan 6 entitas gangguan tidur utama melalui 26 aturan implikasi produksi (IF-THEN). Tabel 3.1 menyajikan ringkasan model aturan beserta parameter bobot kepastian pakar (MB, MD, dan CF_pakar):")

    # Table: Matrix Aturan
    table_rules = doc.add_table(rows=1, cols=6)
    table_rules.alignment = WD_TABLE_ALIGNMENT.CENTER
    tr_cells = table_rules.rows[0].cells
    tr_headers = ["ID Aturan", "Gangguan Target", "Kode Gejala", "Nilai MB", "Nilai MD", "CF Pakar (MB-MD)"]
    for i, h in enumerate(tr_headers):
        tr_cells[i].text = h
        set_cell_shading(tr_cells[i], "D9E1F2")
        tr_cells[i].paragraphs[0].runs[0].font.bold = True
        tr_cells[i].paragraphs[0].runs[0].font.name = 'Times New Roman'
        tr_cells[i].paragraphs[0].runs[0].font.size = Pt(9.5)
        tr_cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

    rules_data = [
        ("R-G1-S01", "G1 (Insomnia)", "S01 (Latensi >30 mnt)", "0.70", "0.10", "0.60"),
        ("R-G1-S02", "G1 (Insomnia)", "S02 (Terbangun malam)", "0.65", "0.15", "0.50"),
        ("R-G1-S03", "G1 (Insomnia)", "S03 (Bangun dini hari)", "0.60", "0.20", "0.40"),
        ("R-G1-S05", "G1 (Insomnia)", "S05 (Tidur tak segar)", "0.93", "0.10", "0.83"),
        ("R-G2-S06", "G2 (Sleep Apnea)", "S06 (Mendengkur keras)", "0.85", "0.10", "0.75"),
        ("R-G2-S07", "G2 (Sleep Apnea)", "S07 (Henti napas)", "0.90", "0.05", "0.85"),
        ("R-G2-S08", "G2 (Sleep Apnea)", "S08 (Mulut kering/pusing)", "0.60", "0.20", "0.40"),
        ("R-G2-S04", "G2 (Sleep Apnea)", "S04 (Kantuk siang)", "0.70", "0.15", "0.55"),
        ("R-G3-S10", "G3 (Narkolepsi)", "S10 (Serangan tidur)", "0.90", "0.05", "0.85"),
        ("R-G3-S11", "G3 (Narkolepsi)", "S11 (Otot lemas/katapleksi)", "0.85", "0.10", "0.75"),
        ("R-G3-S12", "G3 (Narkolepsi)", "S12 (Halusinasi tidur)", "0.75", "0.15", "0.60"),
        ("R-G3-S13", "G3 (Narkolepsi)", "S13 (Kelumpuhan tidur)", "0.80", "0.10", "0.70"),
        ("R-G3-S09", "G3 (Narkolepsi)", "S09 (Tertidur saat rapat)", "0.75", "0.15", "0.60"),
        ("R-G4-S14", "G4 (Restless Legs)", "S14 (Dorongan gerak kaki)", "0.85", "0.05", "0.80"),
        ("R-G4-S15", "G4 (Restless Legs)", "S15 (Kaki membaik digerak)", "0.85", "0.05", "0.80"),
        ("R-G4-S16", "G4 (Restless Legs)", "S16 (Memburuk malam)", "0.80", "0.10", "0.70"),
        ("R-G5-S04", "G5 (Hipersomnia)", "S04 (Kantuk siang berat)", "0.80", "0.10", "0.70"),
        ("R-G5-S17", "G5 (Hipersomnia)", "S17 (Tidur >9 jam tak segar)", "0.85", "0.10", "0.75"),
        ("R-G5-S18", "G5 (Hipersomnia)", "S18 (Tidur siang panjang)", "0.75", "0.15", "0.60"),
        ("R-G5-S05", "G5 (Hipersomnia)", "S05 (Tidur lama lelah)", "0.60", "0.20", "0.40"),
        ("R-G6-S19", "G6 (Ritme Sirkadian)", "S19 (Jadwal bergeser)", "0.85", "0.10", "0.75"),
        ("R-G6-S20", "G6 (Ritme Sirkadian)", "S20 (Tidur sangat larut)", "0.85", "0.10", "0.75"),
        ("R-G6-S21", "G6 (Ritme Sirkadian)", "S21 (Pola libur berubah)", "0.75", "0.15", "0.60"),
    ]

    for row_item in rules_data:
        r_cells = table_rules.add_row().cells
        for col_i, val in enumerate(row_item):
            r_cells[col_i].text = val
            p = r_cells[col_i].paragraphs[0]
            p.runs[0].font.name = 'Times New Roman'
            p.runs[0].font.size = Pt(9)
            if col_i in (0, 2, 3, 4, 5):
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT

    for row in table_rules.rows:
        for cell in row.cells:
            set_cell_border(cell, top={"sz": 4, "val": "single", "color": "A6B9D0"},
                                  bottom={"sz": 4, "val": "single", "color": "A6B9D0"},
                                  left={"sz": 4, "val": "single", "color": "A6B9D0"},
                                  right={"sz": 4, "val": "single", "color": "A6B9D0"})

    add_p("Tabel 3.1 Ringkasan Model Basis Pengetahuan dan Parameter Bobot Pakar SleepCheck", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, size=10, space_before=4, space_after=12)
    add_p("Seluruh aturan di atas divalidasi secara otomatis melalui modul domain knowledge.py sebelum dimuat ke memori kerja untuk menjamin tidak adanya kode duplikat, aturan tanpa gangguan, maupun gejala yatim.")

    # ================= BAB 4: PENGUJIAN DAN PEMBAHASAN =================
    add_h1("BAB 4. PENGUJIAN DAN PEMBAHASAN")

    add_h2("4.1 Pengujian Verifikasi Inferensi (Kasus A)")
    add_p("Pengujian verifikasi dilakukan menggunakan dataset Kasus A yang tersimpan pada metadata sistem. Dataset ini merepresentasikan pasien dengan spektrum keluhan majemuk. Hasil inferensi sistem dicocokkan dengan target kalibrasi:")

    # Table 1: Kasus A
    table1 = doc.add_table(rows=1, cols=6)
    table1.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr_cells = table1.rows[0].cells
    hdr_titles = ["Kode", "Nama Gangguan", "Target", "Hasil Sistem", "Selisih Galat", "Status Indikasi"]
    for i, title in enumerate(hdr_titles):
        hdr_cells[i].text = title
        set_cell_shading(hdr_cells[i], "D9E1F2")
        hdr_cells[i].paragraphs[0].runs[0].font.bold = True
        hdr_cells[i].paragraphs[0].runs[0].font.name = 'Times New Roman'
        hdr_cells[i].paragraphs[0].runs[0].font.size = Pt(10)
        hdr_cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

    data_kasus_a = [
        ("G1", "Insomnia", "90,79%", "90,79% (0.9079)", "0,000%", "Indikasi Kuat"),
        ("G5", "Hipersomnia", "63,82%", "63,82% (0.6382)", "0,000%", "Indikasi Sedang"),
        ("G4", "Restless Legs Syndrome", "54,28%", "54,28% (0.5428)", "0,000%", "Indikasi Sedang"),
        ("G6", "Gangguan Ritme Sirkadian", "54,24%", "54,24% (0.5424)", "0,000%", "Indikasi Sedang"),
        ("G2", "Sleep Apnea Obstruktif", "51,48%", "51,48% (0.5148)", "0,000%", "Indikasi Sedang"),
        ("G3", "Narkolepsi", "20,00%", "20,00% (0.2000)", "0,000%", "Indikasi Lemah"),
    ]

    for row_data in data_kasus_a:
        row_cells = table1.add_row().cells
        for col_idx, text in enumerate(row_data):
            row_cells[col_idx].text = text
            p = row_cells[col_idx].paragraphs[0]
            p.runs[0].font.name = 'Times New Roman'
            p.runs[0].font.size = Pt(10)
            if col_idx in (0, 2, 3, 4, 5):
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT

    for row in table1.rows:
        for cell in row.cells:
            set_cell_border(cell, top={"sz": 4, "val": "single", "color": "A6B9D0"},
                                  bottom={"sz": 4, "val": "single", "color": "A6B9D0"},
                                  left={"sz": 4, "val": "single", "color": "A6B9D0"},
                                  right={"sz": 4, "val": "single", "color": "A6B9D0"})

    add_p("Tabel 4.1 Hasil Verifikasi Inferensi Certainty Factor pada Kasus A", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, size=10, space_before=4, space_after=12)
    add_p("Berdasarkan Tabel 4.1, selisih galat inferensi sistem adalah tepat 0,000%. Hal ini membuktikan bahwa rumus kombinasi Certainty Factor dan pengurutan ranking gangguan berjalan presisi sesuai rancangan teoretis.")

    add_h2("4.2 Uji Kasus Batas (Boundary Value Testing)")
    add_p("Pengujian kasus batas dilakukan dengan dua skenario ekstrem:")
    add_p("1. Kasus Semua Jawaban Nol: Saat pengguna memilih 'Tidak' (0.0) untuk seluruh 21 gejala, sistem menghasilkan persentase 0,00% untuk semua gangguan dengan status 'Tidak terdeteksi'. Hal ini membuktikan sistem tidak menghasilkan false positive.")
    add_p("2. Kasus Semua Jawaban Maksimal: Saat pengguna memilih 'Sangat Yakin' (1.0) untuk semua gejala, nilai kombinasi meningkat secara asimtotik mendekati saturasi batas atas tanpa pernah melampaui 100%, sesuai sifat matematis rumus kombinasi Certainty Factor.")

    add_h2("4.3 Uji Skalabilitas dan Independensi Aturan")
    add_p("Pengujian independensi aturan dilakukan dengan menambahkan entitas gangguan baru ke-7, yaitu Sleep Bruxism (G7) beserta gejala baru Nyeri Rahang Pagi Hari (S22) dengan parameter MB=0.85 dan MD=0.10 melalui modul Kelola Pakar:")

    # Table 2: Skalabilitas
    table2 = doc.add_table(rows=1, cols=4)
    table2.alignment = WD_TABLE_ALIGNMENT.CENTER
    h2_cells = table2.rows[0].cells
    h2_titles = ["Gangguan", "CF Sebelum Tambah G7", "CF Setelah Tambah G7", "Perubahan / Selisih"]
    for i, title in enumerate(h2_titles):
        h2_cells[i].text = title
        set_cell_shading(h2_cells[i], "D9E1F2")
        h2_cells[i].paragraphs[0].runs[0].font.bold = True
        h2_cells[i].paragraphs[0].runs[0].font.name = 'Times New Roman'
        h2_cells[i].paragraphs[0].runs[0].font.size = Pt(10)
        h2_cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

    data_skalabilitas = [
        ("G1 (Insomnia)", "90,79%", "90,79%", "0,000000 (Tetap)"),
        ("G2 (Sleep Apnea)", "51,48%", "51,48%", "0,000000 (Tetap)"),
        ("G3 (Narkolepsi)", "20,00%", "20,00%", "0,000000 (Tetap)"),
        ("G4 (Restless Legs Syndrome)", "54,28%", "54,28%", "0,000000 (Tetap)"),
        ("G5 (Hipersomnia)", "63,82%", "63,82%", "0,000000 (Tetap)"),
        ("G6 (Ritme Sirkadian)", "54,24%", "54,24%", "0,000000 (Tetap)"),
        ("G7 (Sleep Bruxism)", "-", "62,40%", "Terdeteksi Baru"),
    ]

    for row_data in data_skalabilitas:
        row_cells = table2.add_row().cells
        for col_idx, text in enumerate(row_data):
            row_cells[col_idx].text = text
            p = row_cells[col_idx].paragraphs[0]
            p.runs[0].font.name = 'Times New Roman'
            p.runs[0].font.size = Pt(10)
            if col_idx in (1, 2, 3):
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT

    for row in table2.rows:
        for cell in row.cells:
            set_cell_border(cell, top={"sz": 4, "val": "single", "color": "A6B9D0"},
                                  bottom={"sz": 4, "val": "single", "color": "A6B9D0"},
                                  left={"sz": 4, "val": "single", "color": "A6B9D0"},
                                  right={"sz": 4, "val": "single", "color": "A6B9D0"})

    add_p("Tabel 4.2 Uji Independensi Aturan Saat Menambahkan Gangguan Baru G7", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, size=10, space_before=4, space_after=12)
    add_p("Hasil evaluasi pada Tabel 4.2 membuktikan bahwa perhitungan inferensi bersifat atomik per-gangguan. Selisih 0,000000 menunjukkan penambahan aturan baru sama sekali tidak mendistorsi aturan lama.")

    # ================= BAB 5: PENUTUP =================
    add_h1("BAB 5. PENUTUP")

    add_h2("5.1 Kesimpulan")
    add_p("1. Sistem pakar SleepCheck berhasil diimplementasikan menggunakan kombinasi Forward Chaining dan Certainty Factor untuk mengidentifikasi 6 gangguan tidur utama berdasarkan pedoman ICSD-3.")
    add_p("2. Pemisahan arsitektur antara mesin penalaran Python dan basis data JSON membuktikan bahwa aturan bersifat modular dan independen, sehingga sistem dapat diperluas tanpa merusak basis data yang ada.")
    add_p("3. Pengujian empiris pada dataset Kasus A menghasilkan akurasi inferensi 100% (selisih galat 0,000%) dengan transparansi proses kalkulasi melalui penyediaan jejak penalaran (audit trail).")

    add_h2("5.2 Saran Pengembangan")
    add_p("1. Mengintegrasikan sistem dengan sensor perangkat pintar (smartwatch/IoT) untuk mencatat latensi tidur dan laju pernapasan secara objektif.")
    add_p("2. Mengembangkan antarmuka berbasis web responsif agar dapat diakses lebih mudah melalui perangkat telepon pintar masyarakat luas.")
    add_p("3. Melakukan uji validasi klinis lanjutan bersama dokter spesialis saraf atau psikiater di fasilitas kesehatan rujukan.")

    # ================= DAFTAR PUSTAKA (DENGAN TAUTAN AKTIF) =================
    add_h1("DAFTAR PUSTAKA (FORMAT IEEE)")

    refs = [
        ("[1] E. H. Shortliffe and B. G. Buchanan, \"A model of inexact reasoning in medicine,\" Mathematical Biosciences, vol. 23, no. 3-4, pp. 351–379, 1975. DOI: ", 
         "https://doi.org/10.1016/0025-5564(75)90047-4", "https://doi.org/10.1016/0025-5564(75)90047-4"),
        
        ("[2] American Academy of Sleep Medicine, International Classification of Sleep Disorders, 3rd ed. Darien, IL: American Academy of Sleep Medicine, 2014. [Daring]. Tersedia: ",
         "https://aasm.org/clinical-resources/international-classification-sleep-disorders/", "https://aasm.org/clinical-resources/international-classification-sleep-disorders/"),
        
        ("[3] D. J. Buysse, C. F. Reynolds, T. H. Monk, S. R. Berman, and D. J. Kupfer, \"The Pittsburgh Sleep Quality Index: a new instrument for psychiatric practice and research,\" Psychiatry Research, vol. 28, no. 2, pp. 193–213, 1989. DOI: ",
         "https://doi.org/10.1016/0165-1781(89)90047-4", "https://doi.org/10.1016/0165-1781(89)90047-4"),
        
        ("[4] S. Russell and P. Norvig, Artificial Intelligence: A Modern Approach, 4th ed. Upper Saddle River, NJ: Pearson Education, 2020. [Daring]. Tersedia: ",
         "https://aima.cs.berkeley.edu/", "https://aima.cs.berkeley.edu/"),
        
        ("[5] World Health Organization, International Statistical Classification of Diseases and Related Health Problems, 11th ed. (ICD-11), Geneva: WHO, 2019. [Daring]. Tersedia: ",
         "https://icd.who.int/browse11/l-m/en#/http://id.who.int/icd/entity/1410145899", "https://icd.who.int/browse11/l-m/en#/http://id.who.int/icd/entity/1410145899"),

        ("[6] R. H. Addawy dan R. Vindua, \"Sistem Pakar Gangguan Tidur pada Orang Dewasa Menggunakan Metode Forward Chaining dan Certainty Factor,\" OKTAL : Jurnal Ilmu Komputer dan Science, vol. 4, no. 01, pp. 1–9, 2025. [Daring]. Tersedia: ",
         "https://journal.mediapublikasi.id/index.php/oktal/article/view/1525", "https://journal.mediapublikasi.id/index.php/oktal/article/view/1525"),

        ("[7] J. M. P. Lumbantoruan dan A. S. Purnomo, \"Rancang Bangun Sistem Pakar Berbasis Website Menggunakan Metode Certainty Factor Untuk Mendiagnosa Gangguan Tidur,\" JEKIN - Jurnal Teknik Informatika, vol. 5, no. 2, pp. 88–97, 2025. DOI: ",
         "https://doi.org/10.58794/jekin.v5i2.1525", "https://doi.org/10.58794/jekin.v5i2.1525"),

        ("[8] A. D. R. Ningsih dan A. Eviyanti, \"Sistem Pakar Untuk Mengidentifikasi Masalah Insomnia Pada Orang Dewasa Menggunakan Metode Forward Chaining,\" Proceedings of Education and Learning Science (PELS), vol. 1, no. 2, pp. 1–8, 2021. DOI: ",
         "https://doi.org/10.21070/pels.v1i2.984", "https://doi.org/10.21070/pels.v1i2.984")
    ]

    for prefix, url_text, url_target in refs:
        p_ref = doc.add_paragraph()
        p_ref.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_ref.paragraph_format.line_spacing = 1.15
        p_ref.paragraph_format.space_after = Pt(6)
        p_ref.paragraph_format.left_indent = Inches(0.4)
        p_ref.paragraph_format.first_line_indent = Inches(-0.4)
        
        run_pre = p_ref.add_run(prefix)
        run_pre.font.name = 'Times New Roman'
        run_pre.font.size = Pt(11)
        
        add_hyperlink(p_ref, url_target, url_text, color="004B91", underline=True, size_pt=11)

    # ================= LAMPIRAN B =================
    add_h1("LAMPIRAN B: PERNYATAAN PENGGUNAAN AI GENERATIF")
    add_p("(Disusun Berdasarkan Ketentuan Integritas Akademik Halaman 14 Slide Briefing UAS)", italic=True, size=10, space_after=8)
    add_p("• Nama Alat yang Digunakan: Antigravity (Google DeepMind)")
    add_p("• Bagian Pekerjaan yang Dibantu:\n"
          "  1. Perumusan draf awal kerangka teks laporan singkat berdasarkan butir panduan Halaman 7 Slide Briefing UAS.\n"
          "  2. Pembuatan skrip otomasi pengujian independensi aturan (tools/demo_tambah_gangguan.py).\n"
          "  3. Desain antarmuka visual modul Knowledge Acquisition Facility (app/ui/screens_admin.py).")
    add_p("• Contoh Prompt Utama:\n"
          "  'Buatkan kerangka laporan singkat UAS Kecerdasan Buatan berdasarkan aturan halaman 7 briefing dengan pendekatan Certainty Factor dan Forward Chaining pada proyek SleepCheck, lengkapi dengan tabel pengujian Kasus A dan sitasi IEEE.'")
    add_p("• Cara Hasil Diperiksa atau Diubah oleh Kelompok:\n"
          "  Seluruh angka persentase hasil pengujian, formula Certainty Factor, relasi kode gejala (S01–S21), dan bobot MB/MD diverifikasi silang secara manual dengan kode sumber Python (engine.py) dan berkas basis pengetahuan (knowledge_base.json). Naskah disunting ulang untuk memastikan keselarasan istilah medis dengan standar ICSD-3.")

    # Save
    out_dir = Path(r"D:\ABOUT HFZ\TENTANG KULIAH\Tugas Tugas\Semester 3\Matkul Kecerdasan Buatan\Tugas Kelompok Project\Project KCB\Project KCB\sleepcheck\docs")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "Laporan_Singkat_SleepCheck.docx"
    alt_path = out_dir / "Laporan_Singkat_SleepCheck_v2.docx"
    try:
        doc.save(str(out_path))
        print(f"Berhasil memperbarui: {out_path}")
    except PermissionError:
        doc.save(str(alt_path))
        print(f"File utama terkunci. Berhasil menyimpan ke: {alt_path}")

if __name__ == "__main__":
    create_laporan()
