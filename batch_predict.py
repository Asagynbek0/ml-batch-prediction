"""Шаг 3. Batch prediction: читает новые строки из input_data,
делает предсказания и записывает их в predictions."""
import sqlite3
from datetime import datetime

import joblib
import pandas as pd

from config import DB_PATH, MODEL_PATH


def run_batch_prediction() -> int:
    """Один запуск пайплайна. Возвращает число новых предсказаний."""
    started = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{started}] Запуск batch prediction")

    # 1. Подключаемся к базе
    conn = sqlite3.connect(DB_PATH)
    try:
        # 2. Читаем только строки, для которых предсказания ещё нет
        df = pd.read_sql_query(
            """
            SELECT i.* FROM input_data i
            LEFT JOIN predictions p ON p.id = i.id
            WHERE p.id IS NULL
            """,
            conn,
        )
        if df.empty:
            print("  Новых данных нет, предсказывать нечего.")
            return 0

        # 3. Загружаем модель
        artifact = joblib.load(MODEL_PATH)
        model = artifact["model"]
        feature_cols = [f.replace(" ", "_") for f in artifact["feature_names"]]

        # 4. Делаем предсказания (колонки строго в том порядке, как при обучении)
        X = df[feature_cols].to_numpy()
        preds = model.predict(X)

        # 5. Записываем результаты в predictions
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        rows = [(int(i), int(p), timestamp) for i, p in zip(df["id"], preds)]
        conn.executemany(
            "INSERT INTO predictions (id, prediction, prediction_timestamp) VALUES (?, ?, ?)",
            rows,
        )
        conn.commit()

        n_malignant = int((preds == 0).sum())
        print(f"  Обработано строк: {len(rows)} "
              f"(malignant: {n_malignant}, benign: {len(rows) - n_malignant})")
        return len(rows)
    finally:
        conn.close()


if __name__ == "__main__":
    run_batch_prediction()
