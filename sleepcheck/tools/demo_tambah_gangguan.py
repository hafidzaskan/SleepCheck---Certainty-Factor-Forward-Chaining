"""Skrip Demonstrasi & Alat Penambahan Gangguan Baru pada Sistem Pakar SleepCheck.

Fungsi:
1. Membuktikan secara matematis bahwa penambahan gangguan baru TIDAK mengganggu
   perhitungan CF gangguan lama (G1 - G6).
2. Memvalidasi struktur data sesuai aturan sistem (validasi referensial, bobot MB/MD).
3. Opsi --apply untuk menerapkan gangguan baru ke assets/knowledge_base.json (bisa dicoba langsung di GUI).
4. Opsi --restore untuk mengembalikan knowledge base ke kondisi awal (dari backup).

Penggunaan:
  py tools/demo_tambah_gangguan.py           (Simulasi & Uji Pembuktian)
  py tools/demo_tambah_gangguan.py --apply   (Terapkan G7 ke aplikasi utama)
  py tools/demo_tambah_gangguan.py --restore (Kembalikan ke versi original 6 gangguan)
"""

import copy
import json
import shutil
import sys
from pathlib import Path

# Setup path agar modul app bisa di-import
ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from app.domain.engine import evaluate
from app.domain.knowledge import KnowledgeBase, load_knowledge_base, validate
from app.domain.models import Disorder, Rule, Symptom

KB_PATH = ROOT_DIR / "assets" / "knowledge_base.json"
BACKUP_PATH = ROOT_DIR / "assets" / "knowledge_base_backup.json"


def get_sample_new_disorder():
    """Contoh gangguan baru yang siap ditambahkan: Bruxism."""
    new_symptom = {
        "code": "S22",
        "group": "KUALITAS",
        "text": "Rahang terasa kaku, nyeri, atau gigi ngilu saat bangun tidur",
        "helpText": "Sering disertai suara kertakan gigi yang didengar orang lain.",
    }
    new_disorder = {
        "code": "G7",
        "name": "Bruxism (Mengertakkan Gigi)",
        "description": "Kondisi menggesekkan, mengertakkan, atau mengatupkan gigi tanpa sadar saat tidur.",
        "referralAdvice": "Konsultasi ke dokter gigi spesialis untuk pembuatan pelindung gigi (night guard).",
    }
    new_rules = [
        {
            "id": "R-G7-S22",
            "disorderCode": "G7",
            "symptomCode": "S22",
            "mb": 0.85,
            "md": 0.1,
            "note": "Nyeri rahang dan gigi ngilu merupakan indikasi kuat bruxism.",
        },
        {
            "id": "R-G7-S08",
            "disorderCode": "G7",
            "symptomCode": "S08",
            "mb": 0.5,
            "md": 0.2,
            "note": "Sakit kepala pagi hari dan mulut kering juga sering menyertai bruxism.",
        },
    ]
    return new_symptom, new_disorder, new_rules


def build_extended_kb_data(original_raw):
    """Menambahkan G7 ke data JSON original tanpa merusak data lama."""
    data = copy.deepcopy(original_raw)
    new_symptom, new_disorder, new_rules = get_sample_new_disorder()

    # 1. Tambah gejala jika belum ada
    if not any(s["code"] == new_symptom["code"] for s in data["symptoms"]):
        data["symptoms"].append(new_symptom)

    # 2. Tambah gangguan jika belum ada
    if not any(d["code"] == new_disorder["code"] for d in data["disorders"]):
        data["disorders"].append(new_disorder)

    # 3. Tambah aturan jika belum ada
    existing_rule_ids = {r["id"] for r in data["rules"]}
    for rule in new_rules:
        if rule["id"] not in existing_rule_ids:
            data["rules"].append(rule)

    # 4. Sesuaikan metadata
    data["meta"]["symptomCount"] = len(data["symptoms"])
    data["meta"]["disorderCount"] = len(data["disorders"])

    return data


def run_proof_simulation():
    print("=" * 70)
    print("   SIMULASI & PEMBUKTIAN PENAMBAHAN GANGGUAN BARU PADA SISTEM PAKAR")
    print("=" * 70)

    # 1. Pastikan file backup aman
    if not BACKUP_PATH.exists():
        shutil.copyfile(KB_PATH, BACKUP_PATH)
        print(f"[OK] Backup berhasil dibuat: {BACKUP_PATH.name}")
    else:
        print(f"[INFO] Backup sudah tersedia: {BACKUP_PATH.name}")

    # 2. Muat KB Asli
    kb_original = load_knowledge_base(KB_PATH)
    print(f"\n[1] Kondisi Awal Knowledge Base:")
    print(f"    - Jumlah Gejala   : {len(kb_original.symptoms)}")
    print(f"    - Jumlah Gangguan : {len(kb_original.disorders)} ({', '.join(d.code for d in kb_original.disorders)})")
    print(f"    - Jumlah Aturan   : {len(kb_original.rules)}")

    # 3. Bangun KB Baru (dengan G7)
    with open(KB_PATH, "r", encoding="utf-8") as f:
        raw_original = json.load(f)

    raw_new = build_extended_kb_data(raw_original)

    # Konversi ke objek KnowledgeBase untuk pengujian
    symptoms = [Symptom(code=i["code"], text=i["text"], group=i.get("group", "UMUM"), help_text=i.get("helpText", "")) for i in raw_new["symptoms"]]
    disorders = [Disorder(code=i["code"], name=i["name"], description=i.get("description", ""), referral_advice=i.get("referralAdvice", "")) for i in raw_new["disorders"]]
    rules = [Rule(id=i["id"], disorder_code=i["disorderCode"], symptom_code=i["symptomCode"], mb=float(i["mb"]), md=float(i["md"]), note=i.get("note", "")) for i in raw_new["rules"]]
    kb_new = KnowledgeBase(
        version=raw_new.get("version", "1.0.0"),
        symptoms=symptoms,
        disorders=disorders,
        rules=rules,
        thresholds=raw_new.get("thresholds", {}),
        meta=raw_new.get("meta", {}),
    )

    # 4. Validasi Integritas
    problems = validate(kb_new)
    print(f"\n[2] Uji Validasi Integritas (validate()):")
    if problems:
        print("    [GAGAL] Ditemukan masalah validasi:")
        for p in problems:
            print(f"    - {p}")
        return False
    else:
        print("    [BERHASIL] Semua aturan valid! Tidak ada kode duplikat, tidak ada gejala yatim.")
        print(f"    - Data Baru : G7 (Bruxism) + S22 (Nyeri Rahang) + 2 Aturan Relasi")
        print(f"    - Total Sekarang : {len(kb_new.symptoms)} Gejala, {len(kb_new.disorders)} Gangguan, {len(kb_new.rules)} Aturan.")

    # 5. Uji Inferensi: Bandingkan Hasil Evaluasi Kasus Uji
    print(f"\n[3] Uji Matematis Inferensi Forward Chaining & Certainty Factor:")
    print("    Menguji Kasus A (Standar Pengujian Sistem)...")

    # Ambil data input Kasus A dari meta
    case_a = copy.deepcopy(kb_original.meta.get("caseA", {}))
    # Misal pasien juga menjawab gejala S22 bernilai 'Yakin' (0.8)
    case_a_new = copy.deepcopy(case_a)
    case_a_new["S22"] = 0.8

    res_original = evaluate(case_a, kb_original)
    res_new = evaluate(case_a_new, kb_new)

    map_orig = {item.disorder.code: item for item in res_original.disorders}
    map_new = {item.disorder.code: item for item in res_new.disorders}

    print("\n    +------+-----------------------------+-------------+-------------+------------+")
    print("    | Kode | Nama Gangguan               | CF Asli     | CF Baru     | Selisih    |")
    print("    +------+-----------------------------+-------------+-------------+------------+")

    semua_aman = True
    for code in ["G1", "G2", "G3", "G4", "G5", "G6"]:
        cf_asli = map_orig[code].cf_final
        cf_baru = map_new[code].cf_final
        diff = abs(cf_asli - cf_baru)
        if diff > 1e-9:
            semua_aman = False
        print(f"    | {code:<4} | {map_orig[code].disorder.name:<27} | {cf_asli*100:6.2f}% ({cf_asli:.4f}) | {cf_baru*100:6.2f}% ({cf_baru:.4f}) | {diff:8.6f}   |")

    print("    +------+-----------------------------+-------------+-------------+------------+")

    # Tampilkan hasil gangguan baru
    g7_item = map_new["G7"]
    print(f"    | G7   | {g7_item.disorder.name:<27} |     -       | {g7_item.cf_final*100:6.2f}% ({g7_item.cf_final:.4f}) | TERDETEKSI |")
    print("    +------+-----------------------------+-------------+-------------+------------+")

    print("\n[4] Kesimpulan:")
    if semua_aman:
        print("    >>> BUKTI SAH: Selisih CF seluruh gangguan lama (G1-G6) = 0.000000 (100% IDENTIK).")
        print("    >>> Gangguan baru (G7) berhasil terhitung tanpa mengubah sedikit pun nilai aturan lama!")
    else:
        print("    >>> PERINGATAN: Terjadi perubahan pada aturan lama.")

    return raw_new


def apply_changes(raw_new):
    with open(KB_PATH, "w", encoding="utf-8") as f:
        json.dump(raw_new, f, indent=2, ensure_ascii=False)
    print(f"\n[SUKSES] Gangguan G7 (Bruxism) telah disimpan ke: {KB_PATH.name}")
    print("Anda sekarang bisa menjalankan 'py main.py' untuk melihat G7 di antarmuka GUI!")


def restore_backup():
    if not BACKUP_PATH.exists():
        print(f"[GAGAL] File cadangan {BACKUP_PATH.name} tidak ditemukan.")
        return
    shutil.copyfile(BACKUP_PATH, KB_PATH)
    print(f"[SUKSES] Knowledge base telah dikembalikan ke kondisi asli (6 gangguan): {KB_PATH.name}")


if __name__ == "__main__":
    if "--restore" in sys.argv:
        restore_backup()
    elif "--apply" in sys.argv:
        raw_new = run_proof_simulation()
        if raw_new:
            apply_changes(raw_new)
    else:
        run_proof_simulation()
        print("\nPetunjuk:")
        print("  - Jalankan 'py tools/demo_tambah_gangguan.py --apply' untuk mengaktifkan G7 di aplikasi.")
        print("  - Jalankan 'py tools/demo_tambah_gangguan.py --restore' untuk mereset kembali ke 6 gangguan awal.")
