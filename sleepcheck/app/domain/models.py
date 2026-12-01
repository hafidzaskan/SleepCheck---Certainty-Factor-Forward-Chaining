"""Struktur data domain SleepCheck (bebas dari UI dan I/O)."""

from dataclasses import dataclass, field
from typing import List, Optional, Tuple

# Skala linguistik -> CF_user
SCALE: Tuple[Tuple[str, float], ...] = (
    ("Tidak", 0.0),
    ("Tidak tahu", 0.2),
    ("Sedikit yakin", 0.4),
    ("Cukup yakin", 0.6),
    ("Yakin", 0.8),
    ("Sangat yakin", 1.0),
)

SCALE_BY_LABEL = {label: value for label, value in SCALE}
SCALE_LABELS = [label for label, _ in SCALE]


def scale_label(value: float) -> str:
    """Label linguistik untuk sebuah nilai CF_user."""
    for label, numeric in SCALE:
        if abs(numeric - float(value)) < 1e-9:
            return label
    return f"{float(value):.1f}"


@dataclass(frozen=True)
class Symptom:
    code: str
    text: str
    group: str
    help_text: str = ""


@dataclass(frozen=True)
class Disorder:
    code: str
    name: str
    description: str = ""
    referral_advice: str = ""


@dataclass(frozen=True)
class Rule:
    id: str
    disorder_code: str
    symptom_code: str
    mb: float
    md: float
    note: str = ""

    @property
    def cf_pakar(self) -> float:
        """CF_pakar = MB - MD."""
        return self.mb - self.md


@dataclass
class TraceStep:
    order: int
    symptom_code: str
    symptom_text: str
    cf_user: float
    mb: float
    md: float
    cf_pakar: float
    cf_rule: float
    cf_before: float
    cf_after: float
    contributed: bool = True


@dataclass
class DisorderResult:
    disorder: Disorder
    cf_final: float = 0.0
    rank: int = 0
    level: str = "TIDAK_ADA"
    level_label: str = "Tidak terdeteksi"
    advice: str = ""
    trace: List[TraceStep] = field(default_factory=list)

    @property
    def percent(self) -> float:
        return self.cf_final * 100.0

    @property
    def percent_text(self) -> str:
        return f"{round_half_up(self.cf_final * 100.0, 2):.2f}%"


@dataclass
class ScreeningResult:
    created_at: float
    answers: dict
    disorders: List[DisorderResult]
    kb_version: str = ""

    @property
    def top(self) -> Optional[DisorderResult]:
        return self.disorders[0] if self.disorders else None

    @property
    def active_count(self) -> int:
        return sum(1 for value in self.answers.values() if value > 0.0)

    @property
    def confirmed_count(self) -> int:
        """Jumlah gejala yang terkonfirmasi dialami (minimal 'Sedikit yakin' >= 0.4)."""
        return sum(1 for value in self.answers.values() if float(value) >= 0.4)

    @property
    def unknown_count(self) -> int:
        """Jumlah gejala dengan jawaban 'Tidak tahu' (0.0 < value < 0.4)."""
        return sum(1 for value in self.answers.values() if 0.0 < float(value) < 0.4)


def round_half_up(value: float, digits: int) -> float:
    """Pembulatan half-up untuk tampilan (bukan untuk perhitungan)."""
    from decimal import Decimal, ROUND_HALF_UP

    quantum = Decimal(1).scaleb(-digits)
    return float(Decimal(repr(value)).quantize(quantum, rounding=ROUND_HALF_UP))
