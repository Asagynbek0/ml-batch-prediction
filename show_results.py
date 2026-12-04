"""Показывает содержимое таблиц: сколько данных и последние предсказания."""
import sqlite3

import pandas as pd

from config import DB_PATH

conn = sqlite3.connect(DB_PATH)
n_input = conn.execute("SELECT COUNT(*) FROM input_data").fetchone()[0]
n_pred = conn.execute("SELECT COUNT(*) FROM predictions").fetchone()[0]
print(f"input_data: {n_input} строк | predictions: {n_pred} строк | "
      f"ждут предсказания: {n_input - n_pred}\n")

df = pd.read_sql_query(
    """
    SELECT p.id, i.mean_radius, i.mean_area,
           p.prediction,
           CASE p.prediction WHEN 0 THEN 'malignant' ELSE 'benign' END AS class_name,
           p.prediction_timestamp
    FROM predictions p JOIN input_data i ON i.id = p.id
    ORDER BY p.prediction_timestamp DESC, p.id DESC
    LIMIT 10
    """,
    conn,
)
conn.close()
print("Последние 10 предсказаний:")
print(df.to_string(index=False))
