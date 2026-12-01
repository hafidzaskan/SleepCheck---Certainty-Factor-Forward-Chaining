"""Penyimpanan riwayat skrining secara lokal (JSON, tanpa jaringan).

Lokasi berkas: %APPDATA%/SleepCheck/history.json (Windows) atau ~/SleepCheck.
"""

import json
import os
import time
import uuid
from pathlib import Path
from typing import Dict, List, Optional

from ..domain.models import DisorderResult, ScreeningResult, TraceStep

MAX_SESSIONS = 50


def default_store_path() -> Path:
    base = os.environ.get("APPDATA") or str(Path.home())
    return Path(base) / "SleepCheck" / "history.json"


class HistoryStore:
    def __init__(self, path: Optional[Path] = None):
        self.path = Path(path) if path else default_store_path()
        self._data: Dict = {"settings": {}, "sessions": []}
        self.load()

    # ---- I/O -------------------------------------------------------------
    def load(self) -> None:
        if not self.path.exists():
            return
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            # Berkas rusak: mulai baru, jangan hentikan aplikasi.
            return
        if isinstance(data, dict):
            self._data["settings"] = data.get("settings", {}) or {}
            self._data["sessions"] = data.get("sessions", []) or []

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self._data, indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(self.path)

    # ---- Pengaturan ------------------------------------------------------
    def get_setting(self, key: str, default=None):
        return self._data["settings"].get(key, default)

    def set_setting(self, key: str, value) -> None:
        self._data["settings"][key] = value
        self.save()

    # ---- Sesi ------------------------------------------------------------
    def sessions(self) -> List[Dict]:
        return sorted(self._data["sessions"], key=lambda s: s.get("created_at", 0), reverse=True)

    def add_session(self, record: Dict) -> Dict:
        record = dict(record)
        record["id"] = record.get("id") or uuid.uuid4().hex[:12]
        self._data["sessions"].append(record)
        self._data["sessions"] = self.sessions()[:MAX_SESSIONS]
        self.save()
        return record

    def get_session(self, session_id: str) -> Optional[Dict]:
        for record in self._data["sessions"]:
            if record.get("id") == session_id:
                return record
        return None

    def delete_session(self, session_id: str) -> None:
        self._data["sessions"] = [
            r for r in self._data["sessions"] if r.get("id") != session_id
        ]
        self.save()

    def clear_sessions(self) -> None:
        self._data["sessions"] = []
        self.save()


# ---- Serialisasi --------------------------------------------------------
def result_to_record(result: ScreeningResult) -> Dict:
    return {
        "created_at": result.created_at or time.time(),
        "kb_version": result.kb_version,
        "answers": {code: float(value) for code, value in result.answers.items()},
        "disorders": [
            {
                "code": item.disorder.code,
                "cf_final": item.cf_final,
                "rank": item.rank,
                "level": item.level,
                "trace": [
                    {
                        "order": step.order,
                        "symptom_code": step.symptom_code,
                        "symptom_text": step.symptom_text,
                        "cf_user": step.cf_user,
                        "mb": step.mb,
                        "md": step.md,
                        "cf_pakar": step.cf_pakar,
                        "cf_rule": step.cf_rule,
                        "cf_before": step.cf_before,
                        "cf_after": step.cf_after,
                        "contributed": step.contributed,
                    }
                    for step in item.trace
                ],
            }
            for item in result.disorders
        ],
    }


def record_to_result(kb, record: Dict) -> ScreeningResult:
    from ..domain.engine import LEVELS

    disorders = []
    for raw in record.get("disorders", []):
        disorder = kb.disorder(raw["code"])
        level = raw.get("level") or "TIDAK_ADA"
        level_label, advice = LEVELS.get(level, ("-", ""))
        trace = [
            TraceStep(
                order=step["order"],
                symptom_code=step["symptom_code"],
                symptom_text=step["symptom_text"],
                cf_user=step["cf_user"],
                mb=step["mb"],
                md=step["md"],
                cf_pakar=step["cf_pakar"],
                cf_rule=step["cf_rule"],
                cf_before=step["cf_before"],
                cf_after=step["cf_after"],
                contributed=step.get("contributed", True),
            )
            for step in raw.get("trace", [])
        ]
        disorders.append(
            DisorderResult(
                disorder=disorder,
                cf_final=raw["cf_final"],
                rank=raw.get("rank", 0),
                level=level,
                level_label=level_label,
                advice=advice,
                trace=trace,
            )
        )
    disorders.sort(key=lambda item: (item.rank or 99, -item.cf_final))
    return ScreeningResult(
        created_at=record.get("created_at", 0.0),
        answers={k: float(v) for k, v in record.get("answers", {}).items()},
        disorders=disorders,
        kb_version=record.get("kb_version", ""),
    )
