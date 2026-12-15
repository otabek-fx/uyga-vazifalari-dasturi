# Uyga Vazifalari Daftari (`imtihon`)

Ushbu loyiha SQLite ma'lumotlar bazasidan foydalanadigan **Uyga vazifalari daftari** konsol (CLI) dasturidir.

## Loyiha tuzilmasi

- `agents.md` — Loyiha hujjati va dastur bilan ishlash qoidalari.
- `vazifalar.db` — SQLite ma'lumotlar bazasi fayli (`vazifalar` jadvalini saqlaydi).
- `db.py` — Ma'lumotlar bazasiga ulanish, jadval yaratish va CRUD funksiyalari moduli.
- `main.py` — Foydalanuvchi bilan muloqot qiluvchi asosiy menyu va CLI dasturi.
- `test_app.py` — Dastur funksiyalari va ma'lumotlar bazasi operatsiyalarini tekshiruvchi avtomatik testlar.

## Ma'lumotlar bazasi (`vazifalar.db`)

Ma'lumotlar bazasida `vazifalar` nomli jadval mavjud:

| Ustun | Turi | Tavsif |
|---|---|---|
| `id` | `INTEGER PRIMARY KEY AUTOINCREMENT` | Vazifaning takrorlanmas identifikatori |
| `fan` | `TEXT NOT NULL DEFAULT 'Umumiy'` | Fan nomi (masalan, Matematika, Fizika) |
| `vazifa` | `TEXT NOT NULL` | Uyga vazifa matni |
| `malumot` | `TEXT` | Qo'shimcha ma'lumot (ixtiyoriy) |
| `bajarilldi` | `INTEGER NOT NULL DEFAULT 0` | Holati: `0` — bajarilmagan, `1` — bajarilgan |

## Dastur imkoniyatlari

1. **Vazifa qo'shish** — yangi uyga vazifani (fan, vazifa matni, ixtiyoriy ma'lumot) bazaga saqlash.
2. **Vazifalar ro'yxatini ko'rish** — barcha vazifalarni holati bilan jadval ko'rinishida chiqarish.
3. **Vazifani bajarildi deb belgilash** — tanlangan ID bo'yicha vazifa holatini `bajarilgan` (`1`) ga o'zgartirish.
4. **Vazifani o'chirish** — tanlangan ID bo'yicha vazifani bazadan o'chirish.
5. **Dasturdan chiqish** — dasturni xavfsiz yakunlash.

## Xatolarga chidamlilik

- Menyu yoki ID o'rniga harf, bo'sh satr, manfiy son, `0` yoki juda katta son kiritilsa, dastur to'xtamaydi va tushunarli ogohlantirish chiqaradi.
- Bo'sh vazifa matni, mavjud bo'lmagan ID, `Ctrl+C`/`EOF` hamda SQLite xatolarida dastur yiqilmasdan xavfsiz ishlaydi.

## Ishga tushirish

```bash
python3 main.py
```

Testlarni ishga tushirish:

```bash
python3 -m unittest test_app.py -v
```
