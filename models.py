from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()

WEATHER_CHOICES = [
    "Солнечно",
    "Облачно",
    "Дождь",
    "Снег",
    "Ветер",
]


class WeatherEntry(db.Model):
    __tablename__ = "weather_entries"

    id = db.Column(db.Integer, primary_key=True)
    entry_date = db.Column(db.Date, nullable=False, index=True)
    city = db.Column(db.String(100), nullable=False, index=True)
    temperature = db.Column(db.Float, nullable=False)
    weather = db.Column(db.String(20), nullable=False, index=True)
    mood = db.Column(db.String(80), nullable=False)
    note = db.Column(db.Text, nullable=True)

    def __repr__(self):
        return f"<WeatherEntry {self.entry_date} {self.city}>"
