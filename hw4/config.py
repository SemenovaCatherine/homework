"""Настройки дашборда ДЗ 4: дождливые дни в Лондоне и Париже, 2024.

Шаблон преподавателя; настройки изменены с помощью ИИ (Claude).
"""
import os

# Очищенный CSV из ДЗ 3 (одна строка = один город за один день).
CSV_PATH = os.getenv("DATA_FILE", "data/clean.csv")

X_COLUMN = "month"          # ось X: номер месяца
Y_COLUMN = "is_rainy"       # 1 = дождливый день (> 1 мм), 0 = нет
FILTER_COLUMN = "city"

FILTER_OPTIONS = {
    "all": "Оба города",
    "London": "Лондон",
    "Paris": "Париж",
}
DEFAULT_FILTER = "all"

CHART_TYPE = "bar"
AGGREGATION = "sum"         # сумма единиц = число дождливых дней за месяц
X_IS_DATE = False

PAGE_TITLE = "Лондон — самый дождливый?"
PAGE_SUBTITLE = "Дождливые дни (осадки > 1 мм) по месяцам, 2024 год"
FILTER_LABEL = "Выберите город"
X_LABEL = "Месяц"
Y_LABEL = "Количество дождливых дней"
SOURCE_NOTE = "Данные: Open-Meteo Historical Weather API (реанализ), 2024 · open-meteo.com"
