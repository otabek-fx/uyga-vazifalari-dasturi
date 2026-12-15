# AGENTS.md — Uyga vazifalari daftari qoidalari

## Asosiy qoidalar (kamida 4 ta)

1. **Izohlar o'zbekcha:** Barcha kod izohlari, docstringlar va foydalanuvchiga chiqariladigan xabarlar o'zbek tilida yozilsin.
2. **Baza va jadval nomi:** Ma'lumotlar bazasi fayli `vazifalar.db`, jadval nomi esa `vazifalar` (`id`, `fan`, `vazifa`, `muddat`, `bajarildi`) bo'lsin. `UPDATE` va `DELETE` so'rovlarida doimo `WHERE` sharti ishlatilsin.
3. **Xatolarni yashirmaslik:** Xatolar jimgina yutib yuborilmasin (`pass` ishlatilmasin); har bir noto'g'ri kiritish (harf, bo'sh Enter, manfiy son) yoki SQLite xatosi foydalanuvchiga aniq xabar bilan ko'rsatilsin va dastur yiqilmasin.
4. **Ishga tushirmaslik:** Interaktiv `main.py` dasturini avtomatik ravishda ishga tushirib qo'ymaslik kerak — uni foydalanuvchi o'zi terminalda ishga tushiradi.

## Loyiha tuzilmasi

- `AGENTS.md` — loyiha qoidalari va yo'riqnoma.
- `README.md` — dastur tavsifi va ishga tushirish qo'llanmasi.
- `vazifalar.db` — SQLite ma'lumotlar bazasi (`vazifalar` jadvali).
- `db.py` — ma'lumotlar bazasi funksiyalari moduli.
- `main.py` — `while True` sikli asosidagi asosiy menyu dasturi.
- `test_app.py` — avtomatik birlik testlari.

## Ma'lumotlar bazasi (`vazifalar.db`)

`vazifalar` jadvali ustunlari:

| Ustun | Turi | Tavsif |
|---|---|---|
| `id` | `INTEGER PRIMARY KEY AUTOINCREMENT` | Vazifaning takrorlanmas identifikatori |
| `fan` | `TEXT NOT NULL DEFAULT 'Umumiy'` | Fan nomi |
| `vazifa` | `TEXT NOT NULL` | Uyga vazifa matni |
| `muddat` | `TEXT` | Topshirish muddati (ixtiyoriy) |
| `bajarildi` | `INTEGER NOT NULL DEFAULT 0` | Holati: `0` — bajarilmagan, `1` — bajarilgan |
