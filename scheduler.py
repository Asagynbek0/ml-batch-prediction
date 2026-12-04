"""Шаг 4. Автоматический запуск batch prediction по расписанию (APScheduler)."""
import sys

from apscheduler.schedulers.blocking import BlockingScheduler

from batch_predict import run_batch_prediction
from config import INTERVAL_MINUTES

# Интервал можно передать аргументом: python scheduler.py 1
interval = int(sys.argv[1]) if len(sys.argv) > 1 else INTERVAL_MINUTES

scheduler = BlockingScheduler()
scheduler.add_job(run_batch_prediction, "interval", minutes=interval)

print(f"Планировщик запущен: batch prediction каждые {interval} мин. Остановка: Ctrl+C")
run_batch_prediction()  # первый запуск сразу, не ждём интервал

try:
    scheduler.start()
except (KeyboardInterrupt, SystemExit):
    print("Планировщик остановлен.")
