import json

from src.logger import LOG_PATH, GENESIS_HASH, make_hash


def verify():
    """Проверяет целостность хэш-цепочки."""

    if not LOG_PATH.exists():
        print("Журнал событий не найден.")
        return False

    prev_hash = GENESIS_HASH
    count = 0

    with open(LOG_PATH, "r", encoding="utf-8") as file:
        for index, line in enumerate(file, start=1):
            try:
                record = json.loads(line)

                saved_hash = record.pop("hash")

                if record["prev_hash"] != prev_hash:
                    print(f"Нарушена связь в записи №{index}")
                    return False

                calculated_hash = make_hash(
                    record, prev_hash
                )

                if saved_hash != calculated_hash:
                    print(f"Обнаружено изменение записи №{index}")
                    return False

                prev_hash = saved_hash
                count += 1

            except (ValueError, KeyError, TypeError):
                print(f"Повреждена запись №{index}")
                return False

    print("Целостность журнала подтверждена.")
    print(f"Проверено записей: {count}")
    return True


if __name__ == "__main__":
    raise SystemExit(0 if verify() else 1)
