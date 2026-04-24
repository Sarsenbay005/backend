# AutoRent — система аренды автомобилей

Учебный веб-проект на **Django**: сайт аренды автомобилей для автосалона в стиле Kolesa / OLX / Auto.ru.

## Команда:
- Қуанышбай Айда
- Дәулетқалиева Мерей
- Сәрсенбай Айназ
## Стек

- **Backend:** Python, Django, Django ORM, Django Admin
- **База:** SQLite (по умолчанию), структура совместима с PostgreSQL
- **Frontend:** Django Templates, HTML, Bootstrap 5, CSS, минимум JS

## Быстрый старт

### 1. Окружение и зависимости

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 2. База данных

```bash
python manage.py makemigrations
python manage.py migrate
```

### 3. Суперпользователь (для входа в админку)

```bash
python manage.py createsuperuser
```

### 4. Демо-данные

```bash
python manage.py load_cars
python manage.py load_demo_users
python manage.py load_promocodes
```

- `load_cars` — бренды, категории, автомобили
- `load_demo_users` — тестовые пользователи:
  - `student / student12345`
  - `manager / manager12345`
- `load_promocodes` — демо промокоды:
  - `STUDENT10` (10%)
  - `MANAGER15` (15%)

### 5. Запуск сервера

```bash
python manage.py runserver
```

Откройте в браузере: **http://127.0.0.1:8000/**

- Сайт: главная, каталог, детали авто, бронирование
- Админка: **http://127.0.0.1:8000/admin/**

### 6. Проверка тестов

```bash
python manage.py test bookings.tests
```

## Что подготовлено к защите

- Полная авторизация: регистрация, вход, выход
- Каталог с поиском, фильтрами и пагинацией
- Бронирование с валидацией дат и автоподсчетом суммы
- Проверка пересечения бронирований по датам
- Защищенная отмена брони только через `POST`
- Синхронизация статусов брони и автомобиля
- Удобная админка с быстрыми действиями по статусам
- Избранное, сравнение автомобилей, отзывы с рейтингами
- Промокоды и расчет финальной цены бронирования
- Панель менеджера с ключевыми метриками
- Локальные изображения-заглушки автомобилей (без зависимости от интернета)
- Автотесты критичной логики бронирования

## Структура проекта

```text
kolik/
├── car_rental/
├── main/
├── cars/
├── bookings/
├── users/
├── templates/
├── static/
├── media/
├── requirements.txt
├── manage.py
└── README.md
```

## PostgreSQL (по желанию)

В `car_rental/settings.py` есть готовый блок настроек PostgreSQL (закомментирован). Раскомментируйте и укажите свои параметры.
