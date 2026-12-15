# Uyga vazifalari daftari

SQLite ma'lumotlar bazasidan foydalanadigan **Uyga vazifalari daftari** konsol (CLI) dasturi.

## Dastur nima qiladi?

Dastur `while True` sikli asosida ishlaydigan interaktiv menyu orqali uyga vazifalarni boshqarish imkonini beradi:

1. **Vazifa qo'shish** — fan, vazifa matni va topshirish muddatini (`muddat`) `vazifalar.db` bazasidagi `vazifalar` jadvaliga saqlaydi.
2. **Vazifalar ro'yxatini ko'rish** — barcha vazifalarni holati (`Kutilmoqda` / `Bajarildi`) bilan jadval ko'rinishida chiqaradi.
3. **Vazifani bajarildi deb belgilash** — tanlangan `id` bo'yicha vazifaning `bajarildi` ustunini `1` ga yangilaydi.
4. **Vazifani o'chirish** — tanlangan `id` bo'yicha vazifani bazadan o'chiradi.
5. **Dasturdan chiqish** — dasturni xavfsiz yakunlaydi.

Dastur noto'g'ri kiritishlarga (raqam o'rniga harf, bo'sh Enter, manfiy son va hokazo) chidamli.

## Ma'lumotlar bazasi

- Baza fayli: `vazifalar.db` (SQLite)
- Jadval: `vazifalar` (`id`, `fan`, `vazifa`, `muddat`, `bajarildi`)

## Qanday ishga tushiriladi?

```bash
python3 main.py
```

Avtomatik testlarni ishga tushirish:

```bash
python3 -m unittest test_app.py -v
```

## Men nimani o'rgandim

- Python yordamida `sqlite3` bazasiga ulanish, jadval yaratish (`CREATE TABLE IF NOT EXISTS`) va `INSERT`, `SELECT`, `UPDATE`, `DELETE` so'rovlarini `WHERE` sharti bilan xavfsiz bajarishni o'rgandim.
- `AGENTS.md` orqali AI yordamchiga aniq qoidalar berishni hamda noto'g'ri kiritishlarga (`ValueError`, bo'sh matn) chidamli menyu tuzishni o'rgandim.
- Git da `.gitignore` (`__pycache__/`, `*.db`) sozlash, vazifalarni alohida commitlarga bo'lish va GitHub'ga yuklashni amalda qo'lladim.
