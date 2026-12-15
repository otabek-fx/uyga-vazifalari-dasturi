"""Uyga vazifalari daftari dasturi uchun birlik (unit) testlar."""

from pathlib import Path
import sqlite3
import tempfile
import unittest

import db
import main


class TestUygaVazifalarDB(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test_vazifalar.db"
        db.init_db(self.db_path)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_init_db_creates_vazifalar_table(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='vazifalar'"
            ).fetchone()
            columns = [
                info[1]
                for info in conn.execute("PRAGMA table_info(vazifalar)").fetchall()
            ]
        self.assertIsNotNone(row)
        self.assertEqual(columns, ["id", "fan", "vazifa", "malumot", "bajarilldi"])

    def test_crud_operations(self) -> None:
        task_id = db.vazifa_qushish(
            vazifa="12-mashqni yechish",
            fan="Matematika",
            malumot="Darslik 45-bet",
            db_path=self.db_path,
        )
        self.assertEqual(task_id, 1)

        rows = db.vazifalar_ruyxati(db_path=self.db_path)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["fan"], "Matematika")
        self.assertEqual(rows[0]["vazifa"], "12-mashqni yechish")
        self.assertEqual(rows[0]["malumot"], "Darslik 45-bet")
        self.assertEqual(rows[0]["bajarilldi"], 0)

        self.assertEqual(
            db.vazifani_bajarildi_belgilash(task_id, db_path=self.db_path),
            "updated",
        )
        self.assertEqual(
            db.vazifani_bajarildi_belgilash(task_id, db_path=self.db_path),
            "already_done",
        )
        self.assertEqual(
            db.vazifani_bajarildi_belgilash(999, db_path=self.db_path),
            "not_found",
        )

        rows_after = db.vazifalar_ruyxati(db_path=self.db_path)
        self.assertEqual(rows_after[0]["bajarilldi"], 1)

        self.assertTrue(db.vazifani_uchirish(task_id, db_path=self.db_path))
        self.assertFalse(db.vazifani_uchirish(task_id, db_path=self.db_path))
        self.assertEqual(db.vazifalar_ruyxati(db_path=self.db_path), [])

    def test_empty_task_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            db.vazifa_qushish(vazifa="   ", db_path=self.db_path)


class TestCLIWorkflow(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "cli_vazifalar.db"

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_full_cli_flow(self) -> None:
        inputs = iter(
            [
                "2",  # Bo'sh ro'yxatni ko'rish
                "1",  # Vazifa qo'shish
                "Fizika",
                "3-bobni o'qish",
                "Ertaga",
                "2",  # Ro'yxatni ko'rish
                "3",  # Bajarildi deb belgilash
                "1",
                "4",  # Vazifani o'chirish
                "1",
                "9",  # Noto'g'ri menyu tanlovi
                "5",  # Dasturdan chiqish
            ]
        )
        outputs: list[str] = []

        main.run_app(
            db_path=self.db_path,
            input_fn=lambda _: next(inputs),
            output_fn=outputs.append,
        )

        full_output = "\n".join(outputs)
        self.assertIn("Hozircha vazifalar ro'yxati bo'sh.", full_output)
        self.assertIn("Vazifa muvaffaqiyatli qo'shildi (ID: 1).", full_output)
        self.assertIn("Fizika", full_output)
        self.assertIn("3-bobni o'qish", full_output)
        self.assertIn("ID 1 bo'lgan vazifa bajarildi deb belgilandi.", full_output)
        self.assertIn("ID 1 bo'lgan vazifa o'chirildi.", full_output)
        self.assertIn("Noto'g'ri tanlov!", full_output)
        self.assertIn("Dasturdan chiqildi. Xayr!", full_output)

    def test_error_resilience_invalid_inputs_and_letters(self) -> None:
        inputs = iter(
            [
                "salom",  # Menyu o'rniga harf
                "",       # Bo'sh tanlov
                "1",      # Vazifa qo'shish
                "",       # Fan bo'sh -> Umumiy
                "   ",    # Bo'sh vazifa matni (rad etiladi)
                "1",      # Vazifa qo'shish
                "Tarix",
                "Insho yozish",
                "",       # Ma'lumot bo'sh
                "3",      # Bajarildi deb belgilash
                "abc",    # ID o'rniga harf
                "3",
                "-5",     # Manfiy ID
                "3",
                "²",      # Unicode daraja belgisi (isdigit True lekin int() xato beradi)
                "3",
                "999999999999999999999999",  # SQLite chegarasidan katta ID
                "4",      # O'chirish
                "xyz",    # ID o'rniga harf
                "5",      # Chiqish
            ]
        )
        outputs: list[str] = []

        main.run_app(
            db_path=self.db_path,
            input_fn=lambda _: next(inputs),
            output_fn=outputs.append,
        )

        full_output = "\n".join(outputs)
        self.assertIn("Noto'g'ri tanlov!", full_output)
        self.assertIn("Xato: vazifa matni bo'sh bo'lishi mumkin emas.", full_output)
        self.assertIn("Xato: raqam o'rniga harf yoki noto'g'ri belgi kiritildi.", full_output)
        self.assertIn("Xato: ID raqami 1 dan katta butun son bo'lishi kerak.", full_output)
        self.assertIn("Dasturdan chiqildi. Xayr!", full_output)

    def test_eof_during_subprompt_exits_gracefully(self) -> None:
        outputs: list[str] = []
        call_count = 0

        def eof_input(_: str) -> str:
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                return "1"
            raise EOFError

        main.run_app(
            db_path=self.db_path,
            input_fn=eof_input,
            output_fn=outputs.append,
        )
        self.assertIn("Dasturdan chiqildi. Xayr!", "\n".join(outputs))


if __name__ == "__main__":
    unittest.main()
