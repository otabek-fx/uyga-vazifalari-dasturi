"""Uyga vazifalari daftari — konsol (CLI) dasturi."""

from pathlib import Path
import sqlite3
from typing import Callable

from db import (
    DEFAULT_DB_PATH,
    MAX_SQLITE_INT,
    init_db,
    vazifa_qushish,
    vazifalar_ruyxati,
    vazifani_bajarildi_belgilash,
    vazifani_uchirish,
)


def menyuni_chiqarish(output_fn: Callable[[str], None] = print) -> None:
    """Asosiy menyu bandlarini ekranga chiqaradi."""
    output_fn("\n=== UYGA VAZIFALARI DAFTARI ===")
    output_fn("1. Vazifa qo'shish")
    output_fn("2. Vazifalar ro'yxatini ko'rish")
    output_fn("3. Vazifani bajarildi deb belgilash")
    output_fn("4. Vazifani o'chirish")
    output_fn("5. Dasturdan chiqish")


def ruyxatni_chiqarish(
    db_path: Path | str = DEFAULT_DB_PATH,
    output_fn: Callable[[str], None] = print,
) -> bool:
    """Bazadagi barcha vazifalarni jadval ko'rinishida chiqaradi."""
    vazifalar = vazifalar_ruyxati(db_path=db_path)
    if not vazifalar:
        output_fn("\nHozircha vazifalar ro'yxati bo'sh.")
        return False

    output_fn("\n--- VAZIFALAR RO'YXATI ---")
    output_fn(f"{'ID':<4} {'Holat':<14} {'Fan':<16} {'Vazifa':<24} {'Malumot'}")
    output_fn("-" * 76)
    for row in vazifalar:
        holat = "[✓] Bajarildi" if row["bajarilldi"] else "[ ] Kutilmoqda"
        malumot = row["malumot"] or "-"
        output_fn(
            f"{row['id']:<4} {holat:<14} {row['fan']:<16} {row['vazifa']:<24} {malumot}"
        )
    return True


def _id_surash(
    sarlavha: str,
    input_fn: Callable[[str], str],
    output_fn: Callable[[str], None],
) -> int | None:
    """Foydalanuvchidan musbat butun son ko'rinishidagi vazifa ID raqamini oladi."""
    qiymat = input_fn(sarlavha).strip()
    try:
        vazifa_id = int(qiymat)
    except ValueError:
        output_fn("Xato: raqam o'rniga harf yoki noto'g'ri belgi kiritildi. Masalan: 1.")
        return None

    if vazifa_id <= 0 or vazifa_id > MAX_SQLITE_INT:
        output_fn("Xato: ID raqami 1 dan katta butun son bo'lishi kerak.")
        return None
    return vazifa_id


def _qushish_oqimi(
    db_path: Path | str,
    input_fn: Callable[[str], str],
    output_fn: Callable[[str], None],
) -> None:
    fan = input_fn("Fan nomi (bo'sh qoldirilsa 'Umumiy'): ").strip() or "Umumiy"
    vazifa = input_fn("Vazifa matni: ").strip()
    if not vazifa:
        output_fn("Xato: vazifa matni bo'sh bo'lishi mumkin emas.")
        return
    malumot = input_fn("Qo'shimcha ma'lumot (ixtiyoriy, Enter bosing): ").strip() or None
    yangi_id = vazifa_qushish(vazifa=vazifa, fan=fan, malumot=malumot, db_path=db_path)
    output_fn(f"Vazifa muvaffaqiyatli qo'shildi (ID: {yangi_id}).")


def _bajarildi_oqimi(
    db_path: Path | str,
    input_fn: Callable[[str], str],
    output_fn: Callable[[str], None],
) -> None:
    if not ruyxatni_chiqarish(db_path=db_path, output_fn=output_fn):
        return
    vazifa_id = _id_surash("\nBajarildi deb belgilanadigan vazifa ID si: ", input_fn, output_fn)
    if vazifa_id is None:
        return

    natija = vazifani_bajarildi_belgilash(vazifa_id, db_path=db_path)
    if natija == "updated":
        output_fn(f"ID {vazifa_id} bo'lgan vazifa bajarildi deb belgilandi.")
    elif natija == "already_done":
        output_fn(f"ID {vazifa_id} bo'lgan vazifa allaqachon bajarilgan.")
    else:
        output_fn(f"ID {vazifa_id} bo'lgan vazifa topilmadi.")


def _uchirish_oqimi(
    db_path: Path | str,
    input_fn: Callable[[str], str],
    output_fn: Callable[[str], None],
) -> None:
    if not ruyxatni_chiqarish(db_path=db_path, output_fn=output_fn):
        return
    vazifa_id = _id_surash("\nO'chiriladigan vazifa ID si: ", input_fn, output_fn)
    if vazifa_id is None:
        return

    if vazifani_uchirish(vazifa_id, db_path=db_path):
        output_fn(f"ID {vazifa_id} bo'lgan vazifa o'chirildi.")
    else:
        output_fn(f"ID {vazifa_id} bo'lgan vazifa topilmadi.")


def run_app(
    db_path: Path | str = DEFAULT_DB_PATH,
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
) -> None:
    """Dasturning asosiy siklini ishga tushiradi."""
    try:
        init_db(db_path)
    except sqlite3.Error as err:
        output_fn(f"Ma'lumotlar bazasini ochishda xatolik yuz berdi: {err}")
        return

    while True:
        menyuni_chiqarish(output_fn=output_fn)
        try:
            tanlov = input_fn("Tanlovingizni kiriting (1-5): ").strip()
            if tanlov == "1":
                _qushish_oqimi(db_path, input_fn, output_fn)
            elif tanlov == "2":
                ruyxatni_chiqarish(db_path=db_path, output_fn=output_fn)
            elif tanlov == "3":
                _bajarildi_oqimi(db_path, input_fn, output_fn)
            elif tanlov == "4":
                _uchirish_oqimi(db_path, input_fn, output_fn)
            elif tanlov == "5":
                output_fn("Dasturdan chiqildi. Xayr!")
                break
            else:
                output_fn("Noto'g'ri tanlov! Iltimos, 1 dan 5 gacha faqat raqam kiriting.")
        except (EOFError, KeyboardInterrupt):
            output_fn("\nDasturdan chiqildi. Xayr!")
            break
        except ValueError as err:
            output_fn(f"Xato: {err}")
        except sqlite3.Error as err:
            output_fn(f"Ma'lumotlar bazasi xatosi: {err}")
        except Exception as err:
            output_fn(f"Kutilmagan xatolik yuz berdi: {err}")


if __name__ == "__main__":
    run_app()
