"""Autentikasi pakar untuk menjaga akses modul Kelola Basis Pengetahuan.

Bebas dari UI: memakai PBKDF2-HMAC-SHA256 dan perbandingan constant-time.
"""

import hashlib
import hmac
import secrets
from typing import Dict, Optional, Tuple

PBKDF2_ITERATIONS = 100_000
DEFAULT_PAKAR_USERNAME = "pakar"
# Hash bawaan untuk kredensial awal pakar agar tidak tersimpan sebagai teks polos.
_DEFAULT_SALT = "a7c9e2f1048b3d6e91c5a2b8f047d319"
_DEFAULT_HASH = "724edcd5f23e6862fae505f8d1b9ef1d0c1e4186fa845e8b43a03f25b2055a5e"


def hash_password(
    password: str,
    salt: Optional[str] = None,
    iterations: int = PBKDF2_ITERATIONS,
) -> Tuple[str, str]:
    """Hasilkan pasangan (salt_hex, hash_hex) dari kata sandi."""
    salt_hex = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt_hex.encode("utf-8"),
        int(iterations),
    ).hex()
    return salt_hex, digest


def verify_password(
    password: str,
    salt: str,
    expected_hash: str,
    iterations: int = PBKDF2_ITERATIONS,
) -> bool:
    """Verifikasi kata sandi secara constant-time."""
    if not password or not salt or not expected_hash:
        return False
    _, actual_hash = hash_password(password, salt=salt, iterations=iterations)
    return hmac.compare_digest(actual_hash, expected_hash)


def build_auth_record(username: str, password: str) -> Dict:
    """Bangun rekaman kredensial tersandi untuk disimpan di pengaturan lokal."""
    clean_user = (username or "").strip()
    if len(clean_user) < 3:
        raise ValueError("Username pakar minimal 3 karakter.")
    if len(password or "") < 4:
        raise ValueError("Kata sandi minimal 4 karakter.")
    salt, password_hash = hash_password(password)
    return {
        "username": clean_user,
        "salt": salt,
        "password_hash": password_hash,
        "iterations": PBKDF2_ITERATIONS,
    }


def active_username(stored_auth: Optional[Dict] = None) -> str:
    """Username pakar aktif (dari pengaturan tersimpan atau bawaan)."""
    if isinstance(stored_auth, dict) and stored_auth.get("username"):
        return str(stored_auth["username"]).strip()
    return DEFAULT_PAKAR_USERNAME


def verify_pakar_login(
    username: str,
    password: str,
    stored_auth: Optional[Dict] = None,
) -> bool:
    """Periksa kecocokan username & kata sandi terhadap kredensial aktif."""
    clean_user = (username or "").strip()
    if not clean_user or not password:
        return False

    if isinstance(stored_auth, dict) and stored_auth.get("password_hash"):
        expected_user = str(stored_auth.get("username", "")).strip()
        salt = str(stored_auth.get("salt", ""))
        expected_hash = str(stored_auth.get("password_hash", ""))
        iterations = int(stored_auth.get("iterations", PBKDF2_ITERATIONS))
    else:
        expected_user = DEFAULT_PAKAR_USERNAME
        salt = _DEFAULT_SALT
        expected_hash = _DEFAULT_HASH
        iterations = PBKDF2_ITERATIONS

    user_ok = hmac.compare_digest(clean_user.lower(), expected_user.lower())
    pass_ok = verify_password(password, salt, expected_hash, iterations=iterations)
    return user_ok and pass_ok
