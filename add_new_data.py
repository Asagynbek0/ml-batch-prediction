"""Имитация новых данных: добавляет N случайных пациентов в input_data.
Нужно, чтобы показать, что следующий запуск по расписанию их подхватит."""
import sqlite3
import sys

from sklearn.datasets import load_breast_cancer

from config import DB_PATH

n = int(sys.argv[1]) if len(sys.argv) > 1 else 5

df = load_breast_cancer(as_frame=True).frame.drop(columns="target")
df.columns = [c.replace(" ", "_") for c in df.columns]
sample = df.sample(n)

conn = sqlite3.connect(DB_PATH)
sample.to_sql("input_data", conn, if_exists="append", index=False)
total = conn.execute("SELECT COUNT(*) FROM input_data").fetchone()[0]
conn.close()
print(f"Добавлено {n} новых строк. Всего в input_data: {total}")
