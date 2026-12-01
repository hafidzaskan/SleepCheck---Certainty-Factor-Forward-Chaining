"""Smoke test UI: membuka setiap layar tanpa interaksi manual.

Jalankan: python sleepcheck/tools/smoke_ui.py
"""

import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.data.history import HistoryStore  # noqa: E402
from app.domain.knowledge import load_knowledge_base  # noqa: E402
from app.ui.app import SleepCheckApp  # noqa: E402
from app.ui.screens_core import AboutScreen, HomeScreen, OnboardingScreen, SettingsScreen  # noqa: E402
from app.ui.screens_flow import HistoryScreen, ResultScreen, ReviewScreen, TraceScreen, WizardScreen  # noqa: E402
from app.ui.screens_admin import ManageKBScreen, PakarLoginScreen  # noqa: E402

visited = []


def step(app, name, screen, **kwargs):
    app.show(screen, **kwargs)
    app.update_idletasks()
    app.update()
    visited.append(name)
    print(f"  ok  {name}")


def main():
    kb = load_knowledge_base(ROOT / "assets" / "knowledge_base.json")
    store = HistoryStore(Path(tempfile.mkdtemp()) / "history.json")
    app = SleepCheckApp(kb, store)
    app.update_idletasks()

    print("Menelusuri layar:")
    step(app, "Onboarding", AboutScreen, from_onboarding=True)
    step(app, "Onboarding", OnboardingScreen)
    app.accept_consent()
    app.update()
    step(app, "Home", HomeScreen)

    for index in range(len(app.wizard_steps())):
        step(app, f"Wizard {index + 1}", WizardScreen, step=index)

    app.load_case_a()
    app.update()
    step(app, "Review (Kasus A)", ReviewScreen)
    app.compute_result()
    app.update()
    step(app, "Hasil", ResultScreen, result=app.last_result)
    for item in app.last_result.disorders:
        step(app, f"Rincian {item.disorder.code}", TraceScreen, item=item)

    step(app, "Riwayat", HistoryScreen)
    sessions = store.sessions()
    assert sessions, "Sesi Kasus A tidak tersimpan"
    app.open_session(sessions[0]["id"])
    app.update()
    step(app, "Hasil dari riwayat", ResultScreen, result=app.last_result, archived=True)

    step(app, "Pengaturan", SettingsScreen)
    app.show_manage_kb()
    app.update()
    visited.append("Autentikasi Pakar (terkunci)")
    print("  ok  Autentikasi Pakar (terkunci)")
    step(app, "Login Pakar", PakarLoginScreen)
    app.pakar_authenticated = True
    app.pakar_username = "pakar"
    step(app, "Kelola Pakar", ManageKBScreen)
    app.logout_pakar()
    app.update()
    assert not app.pakar_authenticated, "Logout pakar gagal mengunci akses"
    step(app, "Tentang", AboutScreen)

    print(f"\nSelesai: {len(visited)} layar dibuka, {len(sessions)} sesi tersimpan.")
    app.destroy()


if __name__ == "__main__":
    main()
