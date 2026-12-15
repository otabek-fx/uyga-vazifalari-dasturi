"""SQLite ma'lumotlar bazasi bilan ishlash moduli (vazifalar.db)."""

from contextlib import contextmanager
from pathlib import Path
import sqlite3
from typing import Iterator, Literal

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "vazifalar.db"

MarkResult = Literal["updated", "already_done", "not_found"]


@contextmanager
def get_connection(db_path: Path | str = DEFAULT_DB_PATH) -> Iterator[sqlite3.Connection]:
    """Berilgan manzildagi SQLite bazasiga ulanishni ochadi va ish yakunida yopadi."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db(db_path: Path | str = DEFAULT_DB_PATH) -> None:
    """vazifalar jadvali mavjud bo'lmasa uni yaratadi."""
    with get_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS vazifalar (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fan TEXT NOT NULL DEFAULT 'Umumiy',
                vazifa TEXT NOT NULL,
                malumot TEXT,
                bajarilldi INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        conn.commit()


def vazifa_qushish(
    vazifa: str,
    fan: str = "Umumiy",
    malumot: str | None = None,
    db_path: Path | str = DEFAULT_DB_PATH,
) -> int:
    """Yangi uyga vazifani bazaga qo'shadi va uning ID raqamini qaytaradi."""
    matn = vazifa.strip()
    if not matn:
        raise ValueError("Vazifa matni bo'sh bo'lishi mumkin emas.")

    fan_nomi = fan.strip() or "Umumiy"
    malumot_matni = malumot.strip() if malumot and malumot.strip() else None

    init_db(db_path)
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO vazifalar (fan, vazifa, malumot, bajarilldi)
            VALUES (?, ?, ?, 0)
            """,
            (fan_nomi, matn, malumot_matni),
        )
        conn.commit()
        return int(cursor.lastrowid)


def vazifalar_ruyxati(db_path: Path | str = DEFAULT_DB_PATH) -> list[sqlite3.Row]:
    """Barcha vazifalar ro'yxatini qaytaradi (avval bajarilmaganlar, keyin bajarilganlar)."""
    init_db(db_path)
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT id, fan, vazifa, malumot, bajarilldi
            FROM vazifalar
            ORDER BY bajarilldi ASC, id ASC
            """
        ).fetchall()
    return rows


MAX_SQLITE_INT = 9_223_372_036_854_775_807


def _validate_id(vazifa_id: int) -> bool:
    """ID musbat va SQLite INTEGER chegarasida ekanligini tekshiradi."""
    return isinstance(vazifa_id, int) and not isinstance(vazifa_id, bool) and 1 <= vazifa_id <= MAX_SQLITE_INT


def vazifani_bajarildi_belgilash(
    vazifa_id: int,
    db_path: Path | str = DEFAULT_DB_PATH,
) -> MarkResult:
    """Berilgan ID bo'yicha vazifani bajarildi deb belgilaydi."""
    if not _validate_id(vazifa_id):
        return "not_found"

    init_db(db_path)
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT bajarilldi FROM vazifalar WHERE id = ?",
            (vazifa_id,),
        ).fetchone()
        if row is None:
            return "not_found"
        if row["bajarilldi"] == 1:
            return "already_done"

        conn.execute(
            "UPDATE vazifalar SET bajarilldi = 1 WHERE id = ?",
            (vazifa_id,),
        )
        conn.commit()
        return "updated"


def vazifani_uchirish(
    vazifa_id: int,
    db_path: Path | str = DEFAULT_DB_PATH,
) -> bool:
    """Berilgan ID bo'yicha vazifani bazadan o'chiradi. Topilsa True qaytaradi."""
    if not _validate_id(vazifa_id):
        return False

    init_db(db_path)
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            "DELETE FROM vazifalar WHERE id = ?",
            (vazifa_id,),
        )
        conn.commit()
        return cursor.rowcount > 0
