"""Pemuatan dan validasi basis pengetahuan (knowledge_base.json)."""

import json
from pathlib import Path
from typing import Dict, List, Optional

from .models import Disorder, Rule, Symptom


class KnowledgeBaseError(Exception):
    """Basis pengetahuan tidak valid / tidak dapat dimuat."""

    def __init__(self, message: str, problems: Optional[List[str]] = None):
        super().__init__(message)
        self.problems = problems or []


class KnowledgeBase:
    def __init__(self, version, symptoms, disorders, rules, thresholds, meta=None):
        self.version = version
        self.symptoms: List[Symptom] = symptoms
        self.disorders: List[Disorder] = disorders
        self.rules: List[Rule] = rules
        self.thresholds = thresholds
        self.meta = meta or {}
        self._symptom_map = {s.code: s for s in symptoms}
        self._disorder_map = {d.code: d for d in disorders}
        self._rules_by_disorder: Dict[str, List[Rule]] = {}
        for rule in rules:
            self._rules_by_disorder.setdefault(rule.disorder_code, []).append(rule)
        for bucket in self._rules_by_disorder.values():
            bucket.sort(key=lambda r: r.symptom_code)

    def symptom(self, code: str) -> Symptom:
        return self._symptom_map[code]

    def disorder(self, code: str) -> Disorder:
        return self._disorder_map[code]

    def rules_for(self, disorder_code: str) -> List[Rule]:
        return list(self._rules_by_disorder.get(disorder_code, []))


def load_knowledge_base(path) -> KnowledgeBase:
    path = Path(path)
    if not path.exists():
        raise KnowledgeBaseError(f"Basis pengetahuan tidak ditemukan: {path}")
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise KnowledgeBaseError(f"Basis pengetahuan rusak (JSON): {exc}") from exc

    try:
        symptoms = [
            Symptom(
                code=item["code"],
                text=item["text"],
                group=item.get("group", "UMUM"),
                help_text=item.get("helpText", ""),
            )
            for item in raw.get("symptoms", [])
        ]
        disorders = [
            Disorder(
                code=item["code"],
                name=item["name"],
                description=item.get("description", ""),
                referral_advice=item.get("referralAdvice", ""),
            )
            for item in raw.get("disorders", [])
        ]
        rules = [
            Rule(
                id=item["id"],
                disorder_code=item["disorderCode"],
                symptom_code=item["symptomCode"],
                mb=float(item["mb"]),
                md=float(item["md"]),
                note=item.get("note", ""),
            )
            for item in raw.get("rules", [])
        ]
        thresholds = raw.get("thresholds") or {}
    except (KeyError, TypeError, ValueError) as exc:
        raise KnowledgeBaseError(f"Struktur basis pengetahuan tidak lengkap: {exc}") from exc

    kb = KnowledgeBase(
        version=str(raw.get("version", "")),
        symptoms=symptoms,
        disorders=disorders,
        rules=rules,
        thresholds=thresholds,
        meta=raw.get("meta", {}),
    )
    problems = validate(kb)
    if problems:
        raise KnowledgeBaseError("Basis pengetahuan gagal validasi.", problems)
    return kb


def validate(kb: KnowledgeBase) -> List[str]:
    """Mengembalikan daftar pelanggaran; kosong berarti valid."""
    problems: List[str] = []

    if not kb.symptoms:
        problems.append("Tidak ada gejala.")
    if not kb.disorders:
        problems.append("Tidak ada gangguan.")
    if not kb.rules:
        problems.append("Tidak ada aturan.")

    codes = [s.code for s in kb.symptoms]
    if len(codes) != len(set(codes)):
        problems.append("Kode gejala duplikat.")
    dcodes = [d.code for d in kb.disorders]
    if len(dcodes) != len(set(dcodes)):
        problems.append("Kode gangguan duplikat.")

    known_symptoms = set(codes)
    known_disorders = set(dcodes)
    rule_ids = set()

    for rule in kb.rules:
        if rule.id in rule_ids:
            problems.append(f"ID aturan duplikat: {rule.id}")
        rule_ids.add(rule.id)
        if rule.symptom_code not in known_symptoms:
            problems.append(f"{rule.id}: gejala {rule.symptom_code} tidak dikenal.")
        if rule.disorder_code not in known_disorders:
            problems.append(f"{rule.id}: gangguan {rule.disorder_code} tidak dikenal.")
        if not (0.0 <= rule.md <= rule.mb <= 1.0):
            problems.append(
                f"{rule.id}: bobot tidak sah (butuh 0 <= md <= mb <= 1, "
                f"didapat mb={rule.mb}, md={rule.md})."
            )

    for code in dcodes:
        if not kb.rules_for(code):
            problems.append(f"Gangguan {code} tidak memiliki aturan.")

    used = {rule.symptom_code for rule in kb.rules}
    for code in codes:
        if code not in used:
            problems.append(f"Gejala {code} tidak dipakai aturan mana pun.")

    expected_symptoms = kb.meta.get("symptomCount")
    if expected_symptoms is not None and expected_symptoms != len(kb.symptoms):
        problems.append(
            f"Jumlah gejala {len(kb.symptoms)} tidak sesuai meta ({expected_symptoms})."
        )
    expected_disorders = kb.meta.get("disorderCount")
    if expected_disorders is not None and expected_disorders != len(kb.disorders):
        problems.append(
            f"Jumlah gangguan {len(kb.disorders)} tidak sesuai meta ({expected_disorders})."
        )

    for key in ("tinggi", "sedang"):
        if key not in kb.thresholds:
            problems.append(f"Ambang '{key}' tidak didefinisikan di thresholds.")

    return problems
