# Погодный дневник

Учебный проект на Flask для записи погоды, настроения и заметок за день.

## Возможности

- список записей
- добавление, редактирование и удаление
- фильтрация по городу, погоде и дате
- простая статистика
- SQLite база данных создаётся автоматически при первом запуске

## Стек

- Python 3
- Flask
- SQLite
- SQLAlchemy
- Jinja2

## Запуск

1. Установите Python 3.
2. Откройте папку проекта в терминале.
3. Создайте виртуальное окружение:

```bash
python -m venv .venv
```

4. Активируйте окружение:

```bash
.venv\Scripts\activate
```

5. Установите зависимости:

```bash
pip install -r requirements.txt
```

6. Запустите приложение:

```bash
python app.py
```

7. Откройте в браузере:

```text
http://127.0.0.1:5000
```

## Деплой на Render

1. Залейте проект в GitHub.
2. В Render выберите `New -> Web Service`.
3. Подключите свой GitHub-репозиторий.
4. Укажите настройки:

```text
Language: Python 3
Build Command: pip install -r requirements.txt
Start Command: gunicorn app:app --bind 0.0.0.0:$PORT
```

5. Выберите `Free` instance type.
6. После деплоя Render выдаст бесплатный адрес вида `https://your-app.onrender.com`.

## Важно про SQLite на Render

На бесплатном Web Service у Render файловая система временная. Это значит, что SQLite-файл может сбрасываться при redeploy или перезапуске.

Если тебе нужна сохранность данных между перезапусками, лучше перейти на Render Postgres или другой внешний БД-сервис.

## Где хранится база

Файл базы данных создаётся автоматически в папке `instance/weather_diary.db`.

## Структура проекта

- `app.py` — маршруты, валидация, запуск приложения
- `models.py` — модель записи и настройки SQLAlchemy
- `templates/` — HTML-шаблоны
- `static/style.css` — стили
