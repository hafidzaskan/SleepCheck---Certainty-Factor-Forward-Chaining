"""Unit test validasi basis pengetahuan dan laporan."""

import unittest
from pathlib import Path

from app.domain.knowledge import KnowledgeBase, KnowledgeBaseError, load_knowledge_base, validate
from app.domain.models import Disorder, Rule, Symptom
from app.report import build_report_text
from app.domain.engine import evaluate

ASSETS = Path(__file__).resolve().parents[1] / "assets" / "knowledge_base.json"


class KnowledgeBaseTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kb = load_knowledge_base(ASSETS)

    def test_counts(self):
        self.assertEqual(len(self.kb.symptoms), 21)
        self.assertEqual(len(self.kb.disorders), 6)
        self.assertEqual(self.kb.meta["icd"], "ICSD-3")

    def test_every_disorder_has_rules(self):
        for disorder in self.kb.disorders:
            self.assertTrue(self.kb.rules_for(disorder.code), disorder.code)

    def test_every_symptom_used(self):
        used = {rule.symptom_code for rule in self.kb.rules}
        self.assertEqual(used, {s.code for s in self.kb.symptoms})

    def test_all_cf_pakar_positive(self):
        for rule in self.kb.rules:
            self.assertGreaterEqual(rule.cf_pakar, 0.0, rule.id)
            self.assertLessEqual(rule.cf_pakar, 1.0, rule.id)

    def test_thresholds_present(self):
        self.assertIn("tinggi", self.kb.thresholds)
        self.assertIn("sedang", self.kb.thresholds)

    def test_missing_file_raises(self):
        with self.assertRaises(KnowledgeBaseError):
            load_knowledge_base(ASSETS.parent / "tidak-ada.json")


class ValidationTest(unittest.TestCase):
    def _kb(self, rules):
        return KnowledgeBase(
            version="t",
            symptoms=[Symptom("S01", "a", "G"), Symptom("S02", "b", "G")],
            disorders=[Disorder("G1", "Insomnia")],
            rules=rules,
            thresholds={"tinggi": 0.7, "sedang": 0.4},
        )

    def test_invalid_weights_detected(self):
        kb = self._kb([Rule("R1", "G1", "S01", mb=0.2, md=0.5)])
        problems = validate(kb)
        self.assertTrue(any("bobot tidak sah" in p for p in problems))

    def test_unknown_symptom_detected(self):
        kb = self._kb([Rule("R1", "G1", "S99", mb=0.5, md=0.1)])
        problems = validate(kb)
        self.assertTrue(any("tidak dikenal" in p for p in problems))

    def test_duplicate_rule_id_detected(self):
        kb = self._kb([
            Rule("R1", "G1", "S01", mb=0.5, md=0.1),
            Rule("R1", "G1", "S02", mb=0.5, md=0.1),
        ])
        problems = validate(kb)
        self.assertTrue(any("duplikat" in p.lower() for p in problems))

    def test_unused_symptom_detected(self):
        kb = self._kb([Rule("R1", "G1", "S01", mb=0.5, md=0.1)])
        problems = validate(kb)
        self.assertTrue(any("S02" in p for p in problems))


class ReportTest(unittest.TestCase):
    def test_report_contains_key_sections(self):
        kb = load_knowledge_base(ASSETS)
        answers = {k: float(v) for k, v in kb.meta["caseA"].items()}
        result = evaluate(answers, kb, created_at=1_700_000_000)
        text = build_report_text(result, kb)
        self.assertIn("LAPORAN SKRINING", text)
        self.assertIn("90.79%", text)
        self.assertIn("Insomnia", text)
        self.assertIn("bukan diagnosis medis", text)
        self.assertIn("CF_pakar", text)


if __name__ == "__main__":
    unittest.main()
