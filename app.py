from datetime import datetime
from pathlib import Path
from statistics import mean
from collections import Counter
import os

from flask import Flask, flash, redirect, render_template, request, url_for

from models import WeatherEntry, db, WEATHER_CHOICES


BASE_DIR = Path(__file__).resolve().parent


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "weather-diary-secret-key")

    instance_dir = BASE_DIR / "instance"
    instance_dir.mkdir(exist_ok=True)
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{instance_dir / 'weather_diary.db'}"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    with app.app_context():
        db.create_all()

    return app


app = create_app()


def parse_entry_form(form):
    errors = {}

    date_raw = form.get("entry_date", "").strip()
    city = form.get("city", "").strip()
    temperature_raw = form.get("temperature", "").strip()
    weather = form.get("weather", "").strip()
    mood = form.get("mood", "").strip()
    note = form.get("note", "").strip()

    parsed_date = None
    if not date_raw:
        errors["entry_date"] = "Укажите дату."
    else:
        try:
            parsed_date = datetime.strptime(date_raw, "%Y-%m-%d").date()
        except ValueError:
            errors["entry_date"] = "Дата должна быть в формате ГГГГ-ММ-ДД."

    if not city:
        errors["city"] = "Укажите город."
    elif len(city) > 100:
        errors["city"] = "Название города слишком длинное."

    if not temperature_raw:
        errors["temperature"] = "Укажите температуру."
    else:
        try:
            temperature = float(temperature_raw)
        except ValueError:
            errors["temperature"] = "Температура должна быть числом."
        else:
            if temperature < -100 or temperature > 100:
                errors["temperature"] = "Температура выглядит неправдоподобно."

    if weather not in WEATHER_CHOICES:
        errors["weather"] = "Выберите погодное состояние."

    if not mood:
        errors["mood"] = "Укажите настроение."
    elif len(mood) > 80:
        errors["mood"] = "Настроение слишком длинное."

    if len(note) > 500:
        errors["note"] = "Заметка не должна быть длиннее 500 символов."

    data = {
        "entry_date": parsed_date,
        "city": city,
        "temperature": float(temperature_raw) if temperature_raw and "temperature" not in errors else None,
        "weather": weather,
        "mood": mood,
        "note": note,
    }
    return data, errors


def build_filters():
    filters = {
        "city": request.args.get("city", "").strip(),
        "weather": request.args.get("weather", "").strip(),
        "entry_date": request.args.get("entry_date", "").strip(),
    }

    query = WeatherEntry.query

    if filters["city"]:
        query = query.filter(WeatherEntry.city.ilike(f"%{filters['city']}%"))

    if filters["weather"]:
        query = query.filter_by(weather=filters["weather"])

    if filters["entry_date"]:
        try:
            parsed = datetime.strptime(filters["entry_date"], "%Y-%m-%d").date()
            query = query.filter_by(entry_date=parsed)
        except ValueError:
            pass

    entries = query.order_by(WeatherEntry.entry_date.desc(), WeatherEntry.id.desc()).all()
    return entries, filters


def calculate_stats(entries):
    temperatures = [entry.temperature for entry in entries if entry.temperature is not None]
    weather_counter = Counter(entry.weather for entry in entries)

    average_temperature = round(mean(temperatures), 1) if temperatures else None
    most_common_weather = weather_counter.most_common(1)[0][0] if weather_counter else None

    return {
        "count": len(entries),
        "average_temperature": average_temperature,
        "most_common_weather": most_common_weather,
    }


@app.route("/")
def index():
    entries, filters = build_filters()
    stats = calculate_stats(entries)
    return render_template(
        "index.html",
        entries=entries,
        filters=filters,
        stats=stats,
        weather_choices=WEATHER_CHOICES,
    )


@app.route("/add", methods=["GET", "POST"])
def add_entry():
    if request.method == "POST":
        data, errors = parse_entry_form(request.form)
        if errors:
            return render_template(
                "form.html",
                form_title="Добавить запись",
                submit_label="Добавить",
                errors=errors,
                values=request.form,
                weather_choices=WEATHER_CHOICES,
            )

        entry = WeatherEntry(**data)
        db.session.add(entry)
        db.session.commit()
        flash("Запись добавлена.", "success")
        return redirect(url_for("index"))

    return render_template(
        "form.html",
        form_title="Добавить запись",
        submit_label="Добавить",
        errors={},
        values={},
        weather_choices=WEATHER_CHOICES,
    )


@app.route("/edit/<int:entry_id>", methods=["GET", "POST"])
def edit_entry(entry_id):
    entry = WeatherEntry.query.get_or_404(entry_id)

    if request.method == "POST":
        data, errors = parse_entry_form(request.form)
        if errors:
            return render_template(
                "form.html",
                form_title="Редактировать запись",
                submit_label="Сохранить",
                errors=errors,
                values=request.form,
                weather_choices=WEATHER_CHOICES,
                entry=entry,
            )

        entry.entry_date = data["entry_date"]
        entry.city = data["city"]
        entry.temperature = data["temperature"]
        entry.weather = data["weather"]
        entry.mood = data["mood"]
        entry.note = data["note"]
        db.session.commit()
        flash("Запись обновлена.", "success")
        return redirect(url_for("index"))

    values = {
        "entry_date": entry.entry_date.isoformat(),
        "city": entry.city,
        "temperature": entry.temperature,
        "weather": entry.weather,
        "mood": entry.mood,
        "note": entry.note,
    }
    return render_template(
        "form.html",
        form_title="Редактировать запись",
        submit_label="Сохранить",
        errors={},
        values=values,
        weather_choices=WEATHER_CHOICES,
        entry=entry,
    )


@app.route("/delete/<int:entry_id>", methods=["POST"])
def delete_entry(entry_id):
    entry = WeatherEntry.query.get_or_404(entry_id)
    db.session.delete(entry)
    db.session.commit()
    flash("Запись удалена.", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    # Disable the reloader so the app can stay running cleanly in a background process.
    app.run(debug=True, use_reloader=False)
