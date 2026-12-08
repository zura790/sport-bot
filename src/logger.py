import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
from threading import Lock


BASE_DIR = Path(__file__).resolve().parent.parent
LOG_PATH = BASE_DIR / "data" / "events.log"
GENESIS_HASH = "0" * 64
LOG_LOCK = Lock()


def make_hash(record, prev_hash):
    """Вычисляет SHA-256 записи."""
    content = json.dumps(
        record,
        ensure_ascii=False,
        sort_keys=True
    )

    return hashlib.sha256(
        (content + prev_hash).encode("utf-8")
    ).hexdigest()


def read_log():
    """Читает все записи журнала."""
    if not LOG_PATH.exists():
        return []

    with open(LOG_PATH, "r", encoding="utf-8") as file:
        return [json.loads(line) for line in file]


def add_event(category, action, case_id):
    """Добавляет событие в защищённый журнал."""
    with LOG_LOCK:
        records = read_log()

        prev_hash = (
            records[-1]["hash"]
            if records else GENESIS_HASH
        )

        record = {
            "case_id": case_id,
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),
            "category": category,
            "activity": action,
            "prev_hash": prev_hash
        }

        record["hash"] = make_hash(record, prev_hash)

        with open(LOG_PATH, "a", encoding="utf-8") as file:
            file.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )

        return record


def report():
    """Формирует статистику обращений."""
    records = read_log()

    categories = Counter(
        record["category"] for record in records
    )

    actions = Counter(
        record["activity"] for record in records
    )

    return (
        "Статистика спортивного клуба\n"
        f"Всего событий: {len(records)}\n"
        f"Вопросы: {categories['knowledge']}\n"
        f"Заявки: {categories['request']}\n"
        f"Жалобы: {categories['complaint']}\n"
        f"Неизвестные: {categories['unknown']}\n"
        f"Требуют сотрудника: {actions['escalated']}\n"
        f"Отказы: {actions['refused']}\n"
        f"Сбои нейросети: {actions['fallback']}"
    )
