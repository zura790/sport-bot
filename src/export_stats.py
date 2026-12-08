import csv
import json

from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LOG = ROOT / "data" / "events.log"
OUTPUT = ROOT / "data" / "statistics.csv"


def export_statistics():
    if not LOG.exists():
        print("Журнал событий не найден.")
        return

    counts = Counter()

    with LOG.open(encoding="utf-8") as file:
        for line in file:
            if line.strip():
                record = json.loads(line)

                counts[
                    record["category"],
                    record["activity"]
                ] += 1

    with OUTPUT.open(
        "w", encoding="utf-8-sig", newline=""
    ) as file:
        writer = csv.writer(file, delimiter=";")

        writer.writerow([
            "Категория",
            "Действие",
            "Количество"
        ])

        for (category, activity), count in sorted(counts.items()):
            writer.writerow([
                category, activity, count
            ])

    print("Статистика успешно выгружена!")
    print(f"Всего событий: {sum(counts.values())}")
    print(f"Файл: {OUTPUT}")


if __name__ == "__main__":
    export_statistics()
