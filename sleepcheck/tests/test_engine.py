"""Unit test mesin inferensi + kasus acuan Kasus A."""

import random
import unittest
from pathlib import Path

from app.domain.engine import combine, evaluate, level_for
from app.domain.knowledge import load_knowledge_base
from app.domain.models import SCALE

ASSETS = Path(__file__).resolve().parents[1] / "assets" / "knowledge_base.json"

TARGETS = {
    "G1": 0.9079,
    "G5": 0.6382,
    "G4": 0.5428,
    "G6": 0.5424,
    "G2": 0.5148,
    "G3": 0.2000,
}


class EngineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kb = load_knowledge_base(ASSETS)
        cls.case_a = {k: float(v) for k, v in cls.kb.meta["caseA"].items()}

    # ---- Kasus acuan -----------------------------------------------------
    def test_case_a_matches_presentation(self):
        result = evaluate(self.case_a, self.kb)
        scores = {item.disorder.code: item.cf_final for item in result.disorders}
        for code, target in TARGETS.items():
            self.assertAlmostEqual(scores[code], target, places=4,
                                   msg=f"CF {code} tidak sesuai target")

    def test_case_a_display_and_order(self):
        result = evaluate(self.case_a, self.kb)
        order = [item.disorder.code for item in result.disorders]
        self.assertEqual(order, ["G1", "G5", "G4", "G6", "G2", "G3"])
        texts = [item.percent_text for item in result.disorders]
        self.assertEqual(texts, ["90.79%", "63.82%", "54.28%", "54.24%", "51.48%", "20.00%"])
        self.assertEqual([item.rank for item in result.disorders], [1, 2, 3, 4, 5, 6])

    def test_case_a_levels(self):
        result = evaluate(self.case_a, self.kb)
        levels = {item.disorder.code: item.level for item in result.disorders}
        self.assertEqual(levels["G1"], "TINGGI")
        self.assertEqual(levels["G5"], "SEDANG")
        self.assertEqual(levels["G3"], "RENDAH")

    # ---- Invarian --------------------------------------------------------
    def test_bounds_for_random_answers(self):
        rng = random.Random(2026)
        codes = [s.code for s in self.kb.symptoms]
        for _ in range(50):
            answers = {code: rng.choice([label for label, _ in SCALE]) for code in codes}
            answers = {code: dict(SCALE)[label] for code, label in answers.items()}
            for item in evaluate(answers, self.kb).disorders:
                self.assertGreaterEqual(item.cf_final, 0.0)
                self.assertLessEqual(item.cf_final, 1.0)

    def test_order_independence(self):
        base = dict(self.case_a)
        reference = {i.disorder.code: i.cf_final for i in evaluate(base, self.kb).disorders}
        items = list(base.items())
        rng = random.Random(7)
        for _ in range(20):
            rng.shuffle(items)
            shuffled = dict(items)
            current = {i.disorder.code: i.cf_final for i in evaluate(shuffled, self.kb).disorders}
            for code, value in reference.items():
                self.assertAlmostEqual(current[code], value, places=12)

    def test_monotonic_increase(self):
        answers = dict(self.case_a)
        answers["S01"] = 0.4
        low = {i.disorder.code: i.cf_final for i in evaluate(answers, self.kb).disorders}
        answers["S01"] = 1.0
        high = {i.disorder.code: i.cf_final for i in evaluate(answers, self.kb).disorders}
        self.assertGreaterEqual(high["G1"], low["G1"])

    def test_trace_matches_final(self):
        for item in evaluate(self.case_a, self.kb).disorders:
            if item.trace:
                self.assertAlmostEqual(item.trace[-1].cf_after, item.cf_final, places=12)
                self.assertEqual(item.trace[0].cf_before, 0.0)
            else:
                self.assertEqual(item.cf_final, 0.0)

    def test_trace_length_equals_active_rules(self):
        for item in evaluate(self.case_a, self.kb).disorders:
            active = [
                rule for rule in self.kb.rules_for(item.disorder.code)
                if self.case_a.get(rule.symptom_code, 0.0) > 0
            ]
            self.assertEqual(len(item.trace), len(active))

    def test_all_zero_answers(self):
        answers = {s.code: 0.0 for s in self.kb.symptoms}
        result = evaluate(answers, self.kb)
        self.assertTrue(all(item.cf_final == 0.0 for item in result.disorders))
        self.assertTrue(all(item.level == "TIDAK_ADA" for item in result.disorders))
        self.assertEqual(result.active_count, 0)

    def test_all_tidak_tahu_returns_zero_and_tidak_diketahui(self):
        answers = {s.code: 0.2 for s in self.kb.symptoms}
        result = evaluate(answers, self.kb)
        self.assertTrue(all(item.cf_final == 0.0 for item in result.disorders))
        self.assertTrue(all(item.level == "TIDAK_DIKETAHUI" for item in result.disorders))
        self.assertTrue(all(len(item.trace) == 0 for item in result.disorders))
        self.assertEqual(result.confirmed_count, 0)
        self.assertEqual(result.unknown_count, len(self.kb.symptoms))

    def test_mix_tidak_and_tidak_tahu_returns_zero(self):
        answers = {s.code: (0.2 if i % 2 == 0 else 0.0) for i, s in enumerate(self.kb.symptoms)}
        result = evaluate(answers, self.kb)
        self.assertTrue(all(item.cf_final == 0.0 for item in result.disorders))
        self.assertEqual(result.confirmed_count, 0)

    def test_confirmed_insomnia_does_not_trigger_uncertain_disorders(self):
        answers = {s.code: 0.2 for s in self.kb.symptoms}
        answers["S01"] = 0.8
        result = evaluate(answers, self.kb)
        by_code = {item.disorder.code: item for item in result.disorders}
        self.assertGreater(by_code["G1"].cf_final, 0.0)
        for code in ("G2", "G3", "G4", "G5", "G6"):
            self.assertEqual(by_code[code].cf_final, 0.0)
            self.assertEqual(by_code[code].level, "TIDAK_DIKETAHUI")

    def test_single_active_symptom(self):
        answers = {s.code: 0.0 for s in self.kb.symptoms}
        answers["S01"] = 0.8
        result = evaluate(answers, self.kb)
        insomnia = next(i for i in result.disorders if i.disorder.code == "G1")
        expected = 0.8 * (self.kb.rules_for("G1")[0].mb - self.kb.rules_for("G1")[0].md)
        self.assertAlmostEqual(insomnia.cf_final, expected, places=12)

    def test_rejects_out_of_range_answer(self):
        with self.assertRaises(ValueError):
            evaluate({"S01": 1.5}, self.kb)

    def test_level_thresholds(self):
        thresholds = {"tinggi": 0.70, "sedang": 0.40}
        self.assertEqual(level_for(0.0, thresholds), "TIDAK_ADA")
        self.assertEqual(level_for(0.39, thresholds), "RENDAH")
        self.assertEqual(level_for(0.40, thresholds), "SEDANG")
        self.assertEqual(level_for(0.69, thresholds), "SEDANG")
        self.assertEqual(level_for(0.70, thresholds), "TINGGI")

    def test_combine_rule(self):
        self.assertAlmostEqual(combine(0.0, 0.5), 0.5)
        self.assertAlmostEqual(combine(0.5, 0.5), 0.75)
        self.assertAlmostEqual(combine(0.6, 0.72), 0.888)


if __name__ == "__main__":
    unittest.main()
