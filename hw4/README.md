# ДЗ 4: дождливые дни в Лондоне и Париже (Flask + Docker)

Основа — готовый Flask-шаблон преподавателя. Изменены `config.py`, данные и README;
из `Dockerfile` убраны параметры `--trusted-host`, ослаблявшие проверку TLS.

## Данные
- Источник: Open-Meteo Historical Weather API, период 01.01.2024 – 31.12.2024.
- `data/clean.csv` — копия `../data/processed/clean.csv` из ДЗ 3: 732 строки.
- Одна строка — один город за один день.
- Ограничения: реанализ, а не метеостанции; один год; одна точка на город;
  сутки обоих городов считаются по поясу Europe/London.

## Настройки графика
- X: `month`; Y: `is_rainy`; фильтр: `city`.
- Тип: `bar`; агрегация: `sum` (число дождливых дней за месяц).
- Кнопки: «Оба города» (`all`), «Лондон» (`London`), «Париж» (`Paris`).

## Запуск (из папки hw4)
```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python check_setup.py
python app.py
```
Docker:
```bash
docker compose up --build
```
Откройте http://localhost:5000

## Проверочные URL
- `/`
- `/?filter=London`
- `/?filter=Paris`
- `/chart.png?filter=London`
- `/?filter=Berlin` — ошибка 400

## Вывод
За 2024 год: Лондон — 144 дождливых дня, Париж — 173.

![Скриншот](screenshot.png)

## ИИ и сторонний код
Flask-шаблон выдан преподавателем; настройки и README подготовлены с помощью Claude (Anthropic).
