"""Titik masuk aplikasi SleepCheck.

Jalankan: python sleepcheck/main.py
"""

import sys
import tkinter.messagebox as messagebox
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.data.history import HistoryStore  # noqa: E402
from app.domain.knowledge import KnowledgeBaseError, load_knowledge_base  # noqa: E402
from app.ui.app import SleepCheckApp  # noqa: E402


def main():
    try:
        kb = load_knowledge_base(ROOT / "assets" / "knowledge_base.json")
    except KnowledgeBaseError as exc:
        detail = "\n".join(f"• {item}" for item in exc.problems) if exc.problems else str(exc)
        messagebox.showerror("Basis pengetahuan gagal dimuat", detail)
        return 1

    app = SleepCheckApp(kb, HistoryStore())
    app.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
