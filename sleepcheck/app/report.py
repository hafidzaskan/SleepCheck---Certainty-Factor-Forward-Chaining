"""Penyusunan laporan teks dari hasil skrining (tanpa dependensi eksternal)."""

import datetime as _dt

from .domain.models import ScreeningResult, scale_label

DISCLAIMER = (
    "Hasil ini adalah skrining awal berbasis aturan, bukan diagnosis medis. "
    "Certainty Factor mengukur tingkat keyakinan sistem terhadap pola gejala yang "
    "dilaporkan, bukan peluang menderita suatu penyakit."
)


def build_report_text(result: ScreeningResult, kb=None) -> str:
    stamp = _dt.datetime.fromtimestamp(result.created_at or _dt.datetime.now().timestamp())
    lines = []
    add = lines.append

    add("SLEEPCHECK — LAPORAN SKRINING GANGGUAN TIDUR")
    add("=" * 62)
    add(f"Tanggal        : {stamp.strftime('%d-%m-%Y %H:%M')}")
    add(f"Versi basis KB : {result.kb_version or '-'}")
    add(f"Metode         : Forward Chaining + Certainty Factor")
    add("")

    add("RINGKASAN PERINGKAT")
    add("-" * 62)
    if not any(item.cf_final > 0 for item in result.disorders) and result.unknown_count > 0:
        add("Status : TIDAK DIKETAHUI (seluruh jawaban 'Tidak tahu' / tanpa gejala >= 0.4)")
    for item in result.disorders:
        add(f"{item.rank}. {item.disorder.name:<28} {item.percent_text:>7}  ({item.level_label})")
    add("")

    add("JAWABAN PASIEN")
    add("-" * 62)
    symptoms = sorted(result.answers.items())
    for code, value in symptoms:
        text = ""
        if kb is not None:
            try:
                text = kb.symptom(code).text
            except KeyError:
                text = ""
        add(f"{code}  {scale_label(value):<13} {text}")
    add("")

    add("RINCIAN PERHITUNGAN")
    add("-" * 62)
    for item in result.disorders:
        add(f"[{item.disorder.code}] {item.disorder.name} — CF akhir {item.cf_final:.4f} "
            f"({item.percent_text})")
        if not item.trace:
            add("   (tidak ada gejala aktif untuk gangguan ini)")
        for step in item.trace:
            add(
                f"   {step.order:>2}. {step.symptom_code} | CF_user {step.cf_user:.2f} | "
                f"MB {step.mb:.2f} | MD {step.md:.2f} | CF_pakar {step.cf_pakar:.4f} | "
                f"CF_rule {step.cf_rule:.4f} | gabungan {step.cf_after:.4f}"
            )
        add("")

    add("CATATAN")
    add("-" * 62)
    add(DISCLAIMER)
    add("Konsultasikan keluhan Anda kepada dokter untuk pemeriksaan dan diagnosis.")
    add("")
    return "\n".join(lines)
