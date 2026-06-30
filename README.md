# Kirim-Chiqim Hisobi API

Shaxsiy moliyaviy kirim va chiqimlarni boshqarish uchun Django REST Framework asosida yozilgan API. Foydalanuvchilar ro'yxatdan o'tib, tizimga kirib, o'z kirim va chiqimlarini qo'shishi, ko'rishi, tahrirlashi va o'chirishi mumkin.

## Imkoniyatlari

- Foydalanuvchi ro'yxatdan o'tishi (Register)
- Tizimga kirish (Login) va Token orqali autentifikatsiya
- Kirim (Income) qo'shish, ko'rish, tahrirlash, o'chirish (CRUD)
- Chiqim (Expense) qo'shish, ko'rish, tahrirlash, o'chirish (CRUD)
- Har bir foydalanuvchi faqat o'zining ma'lumotlarini ko'ra oladi (permissions)

## Texnologiyalar

- Python 3
- Django
- Django REST Framework
- Token Authentication
- SQLite / PostgreSQL

## O'rnatish

1. Repozitoriyani yuklab oling:
```bash
git clone https://github.com/username/kirim-chiqim-api.git
cd kirim-chiqim-api
```

2. Virtual muhit yarating va faollashtiring:
```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
```

3. Kerakli kutubxonalarni o'rnating:
```bash
pip install -r requirements.txt
```

4. Migratsiyalarni bajaring:
```bash
python manage.py migrate
```

5. Serverni ishga tushiring:
```bash
python manage.py runserver
```

