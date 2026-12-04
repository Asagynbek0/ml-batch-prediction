"""Шаг 2. Создаёт базу данных и таблицы input_data и predictions,
заполняет input_data данными для предсказания."""
import sqlite3

from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split

from config import DB_PATH


def column_name(feature: str) -> str:
    """'mean radius' -> 'mean_radius' (пробелы в названиях колонок неудобны)."""
    return feature.replace(" ", "_")


data = load_breast_cancer()
columns = [column_name(f) for f in data.feature_names]

# В базу кладём только тестовую часть: эти пациенты модель не видела
_, X_new, _, _ = train_test_split(
    data.data, data.target, test_size=0.2, random_state=42, stratify=data.target
)

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.execute("DROP TABLE IF EXISTS predictions")
cur.execute("DROP TABLE IF EXISTS input_data")

# Таблица входных данных: id + каждый признак в своей колонке
feature_cols_sql = ", ".join(f"{c} REAL" for c in columns)
cur.execute(f"CREATE TABLE input_data (id INTEGER PRIMARY KEY AUTOINCREMENT, {feature_cols_sql})")

# Таблица предсказаний: id совпадает с id строки из input_data
cur.execute("""
    CREATE TABLE predictions (
        id INTEGER PRIMARY KEY REFERENCES input_data(id),
        prediction INTEGER NOT NULL,
        prediction_timestamp TEXT NOT NULL
    )
""")

placeholders = ", ".join("?" for _ in columns)
cur.executemany(
    f"INSERT INTO input_data ({', '.join(columns)}) VALUES ({placeholders})",
    X_new.tolist(),
)
conn.commit()

count = cur.execute("SELECT COUNT(*) FROM input_data").fetchone()[0]
conn.close()
print(f"База {DB_PATH} создана. В input_data {count} строк, predictions пустая.")
