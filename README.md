# Batch Prediction Pipeline (Practical Task 7)

Batch-пайплайн предсказаний: модель по расписанию читает новые данные из базы,
делает предсказания и записывает их обратно в базу.

- **Датасет:** Breast Cancer Wisconsin (как в Practical Task 6): 30 признаков, классы `0` = malignant, `1` = benign
- **Модель:** StandardScaler + RandomForest (sklearn Pipeline)
- **База данных:** SQLite (`batch.db`)
- **Планировщик:** APScheduler (Python scheduler), по умолчанию каждые 5 минут

## Структура
| Файл | Что делает |
| --- | --- |
| `config.py` | Настройки: путь к базе, путь к модели, интервал |
| `train_model.py` | Обучает модель и сохраняет `model.joblib` |
| `init_db.py` | Создаёт таблицы `input_data` и `predictions`, заполняет `input_data` |
| `batch_predict.py` | Batch-скрипт: база → модель → предсказания → база |
| `scheduler.py` | Запускает `batch_predict` автоматически по расписанию |
| `add_new_data.py` | Добавляет новые строки в `input_data` (имитация новых данных) |
| `show_results.py` | Показывает содержимое таблиц и последние предсказания |

## Таблицы
**input_data**: `id` + 30 признаков, каждый в своей колонке (`mean_radius`, `mean_texture`, ...)

**predictions**: `id` (= id строки из input_data), `prediction` (0/1), `prediction_timestamp`

## Запуск
```bash
pip install -r requirements.txt
python train_model.py     # 1. обучить модель
python init_db.py         # 2. создать базу и заполнить input_data
python batch_predict.py   # 3. один ручной запуск пайплайна
python show_results.py    # посмотреть результат
```

## Запуск по расписанию
```bash
python scheduler.py       # каждые 5 минут (по умолчанию)
python scheduler.py 1     # каждую минуту (удобно для демонстрации)
```
Пока планировщик работает, в другом терминале можно добавить новые данные:
```bash
python add_new_data.py 5
```
При следующем запуске по расписанию эти 5 строк получат предсказания.

### Альтернатива: cron (Linux/macOS)
```
*/5 * * * * cd /path/to/project && /usr/bin/python3 batch_predict.py >> batch.log 2>&1
```

## Как работает batch_predict.py
1. Подключается к базе
2. Читает только строки `input_data`, для которых ещё нет предсказания (`LEFT JOIN ... WHERE p.id IS NULL`)
3. Загружает модель из `model.joblib`
4. Делает предсказания для всей пачки (batch) сразу
5. Записывает `id`, `prediction`, `prediction_timestamp` в `predictions`

Повторный запуск не создаёт дубликатов: уже обработанные строки пропускаются.
