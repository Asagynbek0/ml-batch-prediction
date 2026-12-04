"""Шаг 1. Обучает модель (как в Practical Task 6) и сохраняет в model.joblib."""
import joblib
from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from config import MODEL_PATH

data = load_breast_cancer()
X_train, X_test, y_train, y_test = train_test_split(
    data.data, data.target, test_size=0.2, random_state=42, stratify=data.target
)

model = Pipeline([
    ("scaler", StandardScaler()),
    ("clf", RandomForestClassifier(n_estimators=200, max_depth=10, random_state=42)),
])
model.fit(X_train, y_train)
print(f"Test accuracy: {accuracy_score(y_test, model.predict(X_test)):.3f}")

joblib.dump(
    {
        "model": model,
        "feature_names": list(data.feature_names),
        "target_names": [str(n) for n in data.target_names],
    },
    MODEL_PATH,
)
print(f"Модель сохранена в {MODEL_PATH}")
