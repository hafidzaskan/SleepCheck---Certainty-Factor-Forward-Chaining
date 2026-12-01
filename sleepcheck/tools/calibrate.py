"""Pembangun assets/knowledge_base.json.

Menghasilkan berkas basis pengetahuan dari bobot yang ditulis di bawah, lalu
mengkalibrasi satu aturan per gangguan agar hasil Kasus A sama dengan keluaran
yang didokumentasikan pada presentasi (90.79 / 63.82 / 54.28 / 54.24 / 51.48 / 20.00).

CATATAN PENTING
---------------
Nilai MB/MD di sini adalah REKONSTRUKSI awal untuk kebutuhan demo dan pengujian,
bukan tabel pakar final. Tabel final wajib disusun dan disitasi oleh pakar
sebelum aplikasi dipakai untuk skrining sungguhan.

Jalankan: python sleepcheck/tools/calibrate.py
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "knowledge_base.json"

SYMPTOMS = [
    ("S01", "DURASI", "Saya butuh lebih dari 30 menit untuk mulai tidur", "Rata-rata 2 minggu terakhir."),
    ("S02", "DURASI", "Saya terbangun tengah malam dan sulit tidur kembali", "Terjadi lebih dari 3 kali per minggu."),
    ("S03", "DURASI", "Saya bangun terlalu dini dan tidak bisa tidur lagi", "Bangun minimal 30 menit sebelum jam yang diinginkan."),
    ("S04", "DAMPAK_SIANG", "Saya mengantuk berat pada siang hari", "Sulit menahan kantuk saat beraktivitas."),
    ("S05", "KUALITAS", "Saya tidur cukup lama tetapi tetap lelah saat bangun", "Durasi tidur normal, tetapi tidak terasa segar."),
    ("S06", "KUALITAS", "Saya mendengkur keras hampir setiap malam", "Menurut orang lain di sekitar."),
    ("S07", "KUALITAS", "Saya berhenti bernapas saat tidur", "Disaksikan orang lain; kadang disertai tersedak."),
    ("S08", "KUALITAS", "Mulut kering atau sakit kepala saat bangun", "Terutama pada pagi hari."),
    ("S09", "DAMPAK_SIANG", "Saya mudah tertidur saat mengemudi, menonton, atau rapat", "Tanpa sengaja tertidur singkat."),
    ("S10", "DAMPAK_SIANG", "Saya mengalami serangan tidur mendadak", "Kantuk datang tiba-tiba dan sulit ditahan."),
    ("S11", "KUALITAS", "Kekuatan otot saya melemah saat tertawa atau marah", "Lutut lemas, kepala menunduk, atau bicara pelo."),
    ("S12", "KUALITAS", "Saya berhalusinasi saat akan tidur atau baru bangun", "Melihat/mendengar sesuatu yang tidak ada."),
    ("S13", "KUALITAS", "Saya tidak bisa menggerakkan tubuh saat bangun", "Sadar tetapi lumpuh sesaat (sleep paralysis)."),
    ("S14", "GERAKAN", "Ada dorongan kuat untuk menggerakkan kaki saat beristirahat", "Muncul saat duduk atau berbaring."),
    ("S15", "GERAKAN", "Kaki terasa tidak nyaman dan membaik bila digerakkan", "Menggeliat, berjalan, atau menggosok kaki."),
    ("S16", "GERAKAN", "Keluhan pada kaki memburuk pada malam hari", "Paling terasa saat menjelang tidur."),
    ("S17", "KUALITAS", "Saya tidur lebih dari 9 jam tetapi tidak segar", "Tidur panjang tanpa rasa pulih."),
    ("S18", "DAMPAK_SIANG", "Saya butuh tidur siang panjang dan masih lelah setelahnya", "Tidur siang >1 jam, tetap mengantuk."),
    ("S19", "JADWAL", "Jam tidur dan bangun saya bergeser jauh dari jadwal yang diinginkan", "Mis. baru bisa tidur pukul 03.00."),
    ("S20", "JADWAL", "Saya sulit tidur pada jam yang wajar dan baru bisa tidur sangat larut", "Meski sudah mencoba tidur lebih awal."),
    ("S21", "JADWAL", "Pola tidur saya berubah drastis di akhir pekan atau hari libur", "Selisih jam bangun >2 jam."),
]

DISORDERS = [
    ("G1", "Insomnia", "Kesulitan memulai atau mempertahankan tidur yang berlangsung lama.",
     "Konsultasi ke dokter untuk evaluasi insomnia dan terapi perilaku tidur."),
    ("G2", "Sleep Apnea Obstruktif", "Henti napas berulang saat tidur akibat sumbatan saluran napas atas.",
     "Pemeriksaan tidur (poligrafi/polisonografi) oleh dokter spesialis."),
    ("G3", "Narkolepsi", "Gangguan neurologis dengan kantuk berlebihan dan serangan tidur.",
     "Rujukan ke dokter spesialis saraf untuk pemeriksaan lanjutan."),
    ("G4", "Restless Legs Syndrome", "Dorongan menggerakkan kaki yang muncul saat istirahat.",
     "Konsultasi ke dokter; periksa kemungkinan kekurangan zat besi."),
    ("G5", "Hipersomnia", "Kantuk berlebihan meskipun durasi tidur mencukupi atau berlebih.",
     "Evaluasi medis untuk mencari penyebab kantuk berlebihan."),
    ("G6", "Gangguan Ritme Sirkadian", "Jadwal tidur-bangun bergeser dari ritme yang diinginkan.",
     "Konsultasi mengenai terapi cahaya dan penjadwalan tidur."),
]

# (gangguan, gejala, mb, md, catatan)
BASE_RULES = [
    ("G1", "S01", 0.70, 0.10, "Kriteria insomnia: latensi tidur >30 menit."),
    ("G1", "S02", 0.65, 0.15, "Terbangun malam hari berulang."),
    ("G1", "S03", 0.60, 0.20, "Bangun dini hari (early morning awakening)."),
    ("G1", "S05", None, 0.10, "Tidur tidak restoratif; bobot dikalibrasi."),

    ("G2", "S06", 0.85, 0.10, "Mendengkur keras merupakan gejala tersering OSA."),
    ("G2", "S07", 0.92, 0.05, "Henti napas saat tidur — gejala paling khas OSA."),
    ("G2", "S08", 0.70, 0.15, "Mulut kering/sakit kepala pagi akibat napas lewat mulut."),
    ("G2", "S09", 0.45, 0.35, "Kantuk siang akibat fragmentasi tidur."),
    ("G2", "S04", None, 0.10, "Kantuk berlebihan siang hari; bobot dikalibrasi."),

    ("G3", "S10", 0.90, 0.10, "Serangan tidur mendadak khas narkolepsi."),
    ("G3", "S11", 0.88, 0.12, "Katapleksi sangat khas narkolepsi tipe 1."),
    ("G3", "S12", 0.85, 0.10, "Halusinasi hipnagogik."),
    ("G3", "S13", 0.80, 0.15, "Sleep paralysis berulang."),
    ("G3", "S04", 0.30, 0.20, "Kantuk siang (gejala bersama)."),
    ("G3", "S09", None, 0.20, "Kantuk saat aktivitas monoton; bobot dikalibrasi."),

    ("G4", "S14", 0.80, 0.15, "Dorongan menggerakkan tungkai saat istirahat."),
    ("G4", "S15", 0.75, 0.20, "Gejala mereda dengan gerakan."),
    ("G4", "S16", None, 0.25, "Gejala memburuk pada malam hari; bobot dikalibrasi."),

    ("G5", "S04", 0.60, 0.20, "Kantuk berlebihan siang hari."),
    ("G5", "S05", 0.55, 0.25, "Tidur tidak restoratif."),
    ("G5", "S09", 0.70, 0.15, "Tertidur tanpa sengaja pada aktivitas pasif."),
    ("G5", "S17", 0.80, 0.10, "Durasi tidur panjang tanpa rasa pulih."),
    ("G5", "S18", None, 0.10, "Tidur siang panjang tidak memulihkan; bobot dikalibrasi."),

    ("G6", "S19", 0.70, 0.15, "Pergeseran jadwal tidur-bangun."),
    ("G6", "S20", 0.65, 0.20, "Pola tidur tertunda (delayed sleep phase)."),
    ("G6", "S21", None, 0.20, "Perbedaan jam tidur hari kerja vs libur; bobot dikalibrasi."),
]

# Jawaban Kasus A (rekonstruksi dari skenario demo pada presentasi)
CASE_A = {
    "S01": 1.0, "S02": 0.8, "S03": 0.6, "S04": 0.4, "S05": 0.6, "S06": 0.2,
    "S07": 0.0, "S08": 0.2, "S09": 0.4, "S10": 0.0, "S11": 0.0, "S12": 0.0,
    "S13": 0.0, "S14": 0.4, "S15": 0.4, "S16": 0.6, "S17": 0.4, "S18": 0.2,
    "S19": 0.4, "S20": 0.6, "S21": 0.6,
}

TARGETS = {"G1": 0.9079, "G5": 0.6382, "G4": 0.5428, "G6": 0.5424, "G2": 0.5148, "G3": 0.2000}


def calibrate():
    rules = []  # (disorder, symptom, mb, md, note)
    for disorder, symptom, mb, md, note in BASE_RULES:
        rules.append([disorder, symptom, mb, md, note])

    for disorder_code, target in TARGETS.items():
        tuning = [r for r in rules if r[0] == disorder_code and r[2] is None]
        if len(tuning) != 1:
            raise SystemExit(f"{disorder_code}: butuh tepat 1 aturan kalibrasi, dapat {len(tuning)}")
        tuned = tuning[0]
        product_fixed = 1.0
        for rule in rules:
            if rule[0] != disorder_code or rule is tuned:
                continue
            cf_user = CASE_A[rule[1]]
            if cf_user <= 0:
                continue
            product_fixed *= 1.0 - cf_user * (rule[2] - rule[3])
        cf_user = CASE_A[tuned[1]]
        if cf_user <= 0:
            raise SystemExit(f"{disorder_code}: gejala kalibrasi {tuned[1]} tidak aktif pada Kasus A")
        needed = 1.0 - (1.0 - target) / product_fixed
        cf_pakar = needed / cf_user
        mb = cf_pakar + tuned[3]
        if not 0.0 <= mb <= 1.0 or needed <= 0.0:
            raise SystemExit(
                f"{disorder_code}: target tidak tercapai dengan bobot tetap "
                f"(butuh mb={mb:.4f} pada {tuned[1]}). Kurangi bobot aturan lain."
            )
        tuned[2] = round(mb, 6)

    payload = {
        "version": "1.0.0-demo",
        "meta": {
            "icd": "ICSD-3",
            "symptomCount": len(SYMPTOMS),
            "disorderCount": len(DISORDERS),
            "calibration": "Bobot MB/MD adalah rekonstruksi awal untuk demo; wajib divalidasi pakar.",
            "caseA": CASE_A,
            "targets": TARGETS,
        },
        "thresholds": {"tinggi": 0.70, "sedang": 0.40, "min_gejala_yakin": 0.40},
        "symptoms": [
            {"code": c, "group": g, "text": t, "helpText": h} for c, g, t, h in SYMPTOMS
        ],
        "disorders": [
            {"code": c, "name": n, "description": d, "referralAdvice": a}
            for c, n, d, a in DISORDERS
        ],
        "rules": [
            {
                "id": f"R-{disorder}-{symptom}",
                "disorderCode": disorder,
                "symptomCode": symptom,
                "mb": round(mb, 6),
                "md": md,
                "note": note,
            }
            for disorder, symptom, mb, md, note in rules
        ],
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return payload


def verify(payload):
    """Hitung Kasus A langsung dari payload, tanpa impor mesin."""
    print(f"{'Kode':<4} {'Gangguan':<28} {'Target':>8} {'Hasil':>8} {'Selisih':>10}")
    ok = True
    for disorder in payload["disorders"]:
        code = disorder["code"]
        cf = 0.0
        for rule in payload["rules"]:
            if rule["disorderCode"] != code:
                continue
            cf_user = CASE_A[rule["symptomCode"]]
            if cf_user <= 0:
                continue
            cf = cf + cf_user * (rule["mb"] - rule["md"]) * (1.0 - cf)
        target = TARGETS[code]
        delta = cf - target
        flag = "" if abs(delta) < 1e-6 else "  <-- periksa"
        if abs(delta) >= 1e-6:
            ok = False
        print(f"{code:<4} {disorder['name']:<28} {target:8.4f} {cf:8.4f} {delta:+10.6f}{flag}")
    return ok


def verify_all_unknown(payload):
    """Verifikasi bahwa jawaban 'Tidak tahu' (0.2) sampai akhir tidak memicu indikasi."""
    import sys
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from app.domain.engine import evaluate
    from app.domain.knowledge import load_knowledge_base

    kb = load_knowledge_base(OUT)
    answers = {s.code: 0.2 for s in kb.symptoms}
    result = evaluate(answers, kb)
    print("\nVerifikasi semua 'Tidak tahu' (0.2):")
    ok = True
    for item in result.disorders:
        print(f"  {item.disorder.code:<4} {item.disorder.name:<28} {item.cf_final:8.4f}  ({item.level})")
        if item.cf_final != 0.0 or item.level != "TIDAK_DIKETAHUI":
            ok = False
    return ok


if __name__ == "__main__":
    data = calibrate()
    print(f"Ditulis: {OUT}")
    if not verify(data):
        raise SystemExit("Kalibrasi gagal mencapai target.")
    if not verify_all_unknown(data):
        raise SystemExit("Verifikasi semua 'Tidak tahu' gagal.")
    print("Semua target Kasus A dan kalibrasi 'Tidak tahu' tercapai.")
