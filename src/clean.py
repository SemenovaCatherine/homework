"""ДЗ 3: воспроизводимая очистка снимка Open-Meteo (raw -> processed).

Использование ИИ: код написан с помощью Claude (Anthropic).
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw" / "weather_snapshot_2026-12-14.csv"
OUT_DIR = ROOT / "data" / "processed"

CITIES = {"London", "Paris"}
KEY = ["city", "date"]
RAINY_MM = 1.0      # дождливый день: осадки строго больше 1 мм (как в ДЗ 1)
MAX_MM = 500.0      # заведомо неправдоподобная суточная сумма для этих городов
MIN_SHARE = 0.95    # должно сохраниться не менее 95% строк


def log(journal, field, rule, why, before, after, risk):
    """Добавляет запись в журнал очистки."""
    journal.append({
        "Поле": field, "Правило": rule, "Почему оно подходит": why,
        "Строк до": before, "Строк после": after, "Что могли потерять": risk,
    })


def load_raw(path: Path) -> pd.DataFrame:
    """Читает сырой снимок строками: типы задаём сами. Файл не меняется."""
    return pd.read_csv(path, dtype="string")


def convert_types(df: pd.DataFrame, journal: list) -> pd.DataFrame:
    """Приводит дату, город и осадки к нужным типам."""
    out = df.copy()
    out["date"] = pd.to_datetime(out["date"], format="%Y-%m-%d", errors="coerce")
    out["city"] = out["city"].str.strip()
    out["precipitation_sum"] = pd.to_numeric(out["precipitation_sum"], errors="coerce")
    log(journal, "date, city, precipitation_sum",
        "Дата YYYY-MM-DD, город без лишних пробелов, осадки - число; неверное значение -> пропуск",
        "Неверное значение не подменяется выдуманным",
        len(df), len(out), "Ничего: строки на этом шаге не удаляются")
    return out


def drop_missing(df: pd.DataFrame, journal: list) -> pd.DataFrame:
    """Удаляет строки без критических значений (пропуски не заполняются)."""
    out = df.dropna(subset=["date", "city", "precipitation_sum"])
    log(journal, "date, city, precipitation_sum", "Удалить строки с пропуском",
        "Без этих полей нельзя определить, был ли дождливый день; 0 мм вместо пропуска исказил бы ответ",
        len(df), len(out), "Дни с неизвестными осадками")
    return out


def drop_impossible(df: pd.DataFrame, journal: list) -> pd.DataFrame:
    """Удаляет отрицательные осадки и неизвестные города."""
    out = df[df["precipitation_sum"] >= 0]
    log(journal, "precipitation_sum", "Оставить значения >= 0",
        "Осадки не могут быть отрицательными", len(df), len(out), "Ошибочные наблюдения")
    result = out[out["city"].isin(CITIES)]
    log(journal, "city", "Оставить London и Paris",
        "Вопрос исследования касается только этих городов", len(out), len(result),
        "Строки с опечатками в названии города")
    return result


def drop_duplicates(df: pd.DataFrame, journal: list) -> pd.DataFrame:
    """Удаляет полные дубликаты; конфликт по ключу останавливает конвейер."""
    out = df.drop_duplicates()
    log(journal, "все поля", "Удалить полные дубликаты",
        "Повтор не несёт новой информации", len(df), len(out), "Ничего: копия остаётся")
    conflicts = out[out.duplicated(KEY, keep=False)]
    if not conflicts.empty:
        raise ValueError(f"Разные значения для одного ключа {KEY}:\n{conflicts}")
    log(journal, "city + date", "Проверить уникальность ключа; при конфликте - остановка",
        "Нельзя выбрать одну из противоречащих версий наугад", len(out), len(out), "Ничего")
    return out


def add_features(df: pd.DataFrame, journal: list) -> pd.DataFrame:
    """Добавляет месяц и признак дождливого дня; выбросы сохраняются."""
    out = df.sort_values(KEY).reset_index(drop=True)
    out["month"] = out["date"].dt.month
    out["is_rainy"] = (out["precipitation_sum"] > RAINY_MM).astype(int)
    log(journal, "precipitation_sum", "Выбросы (сильные ливни) не удалять",
        "Ливни 30-55 мм в сутки редки, но возможны",
        len(df), len(out), "Ничего; средние чувствительны к таким дням")
    return out


def validate(df: pd.DataFrame, raw_rows: int) -> None:
    """Инварианты результата."""
    assert not df.empty, "Результат пуст"
    assert df[KEY].notna().all().all(), "Пустой ключ"
    assert not df.duplicated(KEY).any(), "Ключ city + date не уникален"
    assert df["precipitation_sum"].notna().all(), "Есть пропуски в осадках"
    assert df["precipitation_sum"].between(0, MAX_MM).all(), "Осадки вне диапазона"
    assert set(df["city"]) == CITIES, "Неожиданный набор городов"
    assert df["date"].between("2024-01-01", "2024-12-31").all(), "Дата вне 2024 года"
    assert len(df) >= raw_rows * MIN_SHARE, "Потеряно более 5% строк"


def report(raw: pd.DataFrame, df: pd.DataFrame) -> None:
    """Печатает краткий отчёт о качестве и результате."""
    print(f"Строк: {len(raw)} -> {len(df)}")
    print(f"Пропусков в raw: {int(raw.isna().sum().sum())}")
    print(f"Полных дубликатов в raw: {int(raw.duplicated().sum())}")
    print(f"Повторов ключа city+date в raw: {int(raw.duplicated(KEY).sum())}")
    days = pd.date_range("2024-01-01", "2024-12-31")
    for city, group in df.groupby("city"):
        print(f"{city}: отсутствующих дат {len(days.difference(group['date']))}, "
              f"дождливых дней {group['is_rainy'].sum()}, "
              f"максимум {group['precipitation_sum'].max():.1f} мм")
    print("Все проверки пройдены")


def main() -> None:
    journal = []
    raw = load_raw(RAW_PATH)
    clean = (
        raw.pipe(convert_types, journal)
        .pipe(drop_missing, journal)
        .pipe(drop_impossible, journal)
        .pipe(drop_duplicates, journal)
        .pipe(add_features, journal)
    )
    validate(clean, len(raw))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    clean.to_csv(OUT_DIR / "clean.csv", index=False, date_format="%Y-%m-%d")
    pd.DataFrame(journal).to_csv(OUT_DIR / "cleaning_journal.csv", index=False)
    report(raw, clean)


if __name__ == "__main__":
    main()
