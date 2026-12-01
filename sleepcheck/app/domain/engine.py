"""Mesin inferensi Forward Chaining + Certainty Factor.

Bebas dari UI, I/O, dan basis data: dapat diuji sepenuhnya lewat unit test.
"""

from typing import Dict, List

from .knowledge import KnowledgeBase
from .models import DisorderResult, ScreeningResult, TraceStep

LEVELS = {
    "TINGGI": ("Indikasi kuat", "Sangat disarankan berkonsultasi dengan dokter."),
    "SEDANG": ("Indikasi sedang", "Perlu pemantauan; konsultasi bila keluhan berlanjut."),
    "RENDAH": ("Indikasi lemah", "Pantau pola tidur Anda selama 2 minggu ke depan."),
    "TIDAK_DIKETAHUI": (
        "Tidak diketahui",
        "Seluruh gejala terkait dijawab 'Tidak tahu' atau 'Tidak' (belum ada gejala terkonfirmasi ≥ 'Sedikit yakin'), sehingga hasil belum dapat disimpulkan.",
    ),
    "TIDAK_ADA": ("Tidak terdeteksi", "Tidak ada pola gejala yang menonjol untuk gangguan ini."),
}


def level_for(cf: float, thresholds: Dict[str, float]) -> str:
    if cf <= 0.0:
        return "TIDAK_ADA"
    if cf >= float(thresholds.get("tinggi", 0.70)):
        return "TINGGI"
    if cf >= float(thresholds.get("sedang", 0.40)):
        return "SEDANG"
    return "RENDAH"


def combine(cf_lama: float, cf_baru: float) -> float:
    """CF_gabung = CF_lama + CF_baru * (1 - CF_lama)."""
    return cf_lama + cf_baru * (1.0 - cf_lama)


def evaluate_disorder(answers: Dict[str, float], kb: KnowledgeBase, disorder) -> DisorderResult:
    min_confirmed = float(kb.thresholds.get("min_gejala_yakin", 0.4))
    rule_inputs = [
        (rule, float(answers.get(rule.symptom_code, 0.0)))
        for rule in kb.rules_for(disorder.code)
    ]

    # Kalibrasi ketidakpastian: bila seluruh gejala gangguan hanya dijawab 'Tidak' (0.0)
    # atau 'Tidak tahu' (< min_confirmed), sistem tidak menyimpulkan indikasi gangguan.
    has_confirmed = any(cf_user >= min_confirmed for _, cf_user in rule_inputs)
    if not has_confirmed:
        has_unknown = any(0.0 < cf_user < min_confirmed for _, cf_user in rule_inputs)
        level = "TIDAK_DIKETAHUI" if has_unknown else "TIDAK_ADA"
        level_label, advice = LEVELS[level]
        return DisorderResult(
            disorder=disorder,
            cf_final=0.0,
            level=level,
            level_label=level_label,
            advice=advice,
            trace=[],
        )

    active = [(rule, cf_user) for rule, cf_user in rule_inputs if cf_user > 0.0]

    cf = 0.0
    trace: List[TraceStep] = []
    for order, (rule, cf_user) in enumerate(active, start=1):
        cf_rule = cf_user * rule.cf_pakar
        before = cf
        cf = combine(before, cf_rule)
        trace.append(
            TraceStep(
                order=order,
                symptom_code=rule.symptom_code,
                symptom_text=kb.symptom(rule.symptom_code).text,
                cf_user=cf_user,
                mb=rule.mb,
                md=rule.md,
                cf_pakar=rule.cf_pakar,
                cf_rule=cf_rule,
                cf_before=before,
                cf_after=cf,
                contributed=cf_rule > 0.0,
            )
        )

    cf_final = min(1.0, max(0.0, cf))
    level = level_for(cf_final, kb.thresholds)
    level_label, advice = LEVELS[level]
    return DisorderResult(
        disorder=disorder,
        cf_final=cf_final,
        level=level,
        level_label=level_label,
        advice=advice,
        trace=trace,
    )


def evaluate(answers: Dict[str, float], kb: KnowledgeBase, created_at: float = 0.0) -> ScreeningResult:
    """Forward chaining: fakta (gejala) -> aturan terpicu -> CF gabungan per gangguan."""
    for code, value in answers.items():
        if not 0.0 <= float(value) <= 1.0:
            raise ValueError(f"Nilai jawaban {code} di luar rentang 0..1: {value}")

    results = [evaluate_disorder(answers, kb, disorder) for disorder in kb.disorders]
    results.sort(key=lambda item: (-item.cf_final, item.disorder.code))
    for index, item in enumerate(results, start=1):
        item.rank = index

    return ScreeningResult(
        created_at=created_at,
        answers={code: float(value) for code, value in answers.items()},
        disorders=results,
        kb_version=kb.version,
    )
