import csv
import sys
import time

from pathlib import Path
from collections import defaultdict
from datetime import datetime, timezone
from statistics import mean

from src.benchmark import QUESTIONS
from src.dialogue import Dialogue
from src.knowledge import load_knowledge


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "process_events.csv"

STAGES = {
    ("src.agent", "handle"): "Логика агента",
    ("src.ai", "choose_tool"): "Выбор инструмента",
    ("src.ai", "ask_ollama"): "Запрос к нейросети",
    ("src.ai", "answer_from_web"): "Ответ по сайту",
    ("src.web_search", "get_web_information"): "Получение веб-данных",
    ("src.schedule_search", "search_schedule"): "Поиск расписания",
    ("src.documents", "find_documents"): "Поиск документов",
    ("src.documents", "read_document"): "Чтение документа",
    ("src.knowledge", "find_answer"): "Поиск в базе знаний"
}


def run():
    knowledge = load_knowledge()
    events = []
    transitions = defaultdict(list)

    for number, question in enumerate(QUESTIONS, 1):
        dialogue = Dialogue()
        case_id = f"test-{number:02d}"
        timeline = []

        def record(activity):
            timeline.append((
                case_id,
                activity,
                datetime.now(timezone.utc).isoformat(),
                time.perf_counter()
            ))

        def profiler(frame, event, arg):
            key = (
                frame.f_globals.get("__name__"),
                frame.f_code.co_name
            )

            if key in STAGES:
                if event == "call":
                    record(STAGES[key] + ": начало")
                elif event == "return":
                    record(STAGES[key] + ": конец")

        print(f"Проверка {number}: {question}", flush=True)

        previous = sys.getprofile()
        record("Получение вопроса")

        try:
            sys.setprofile(profiler)
            dialogue.handle(question, knowledge)
        finally:
            sys.setprofile(previous)

        record("Ответ сформирован")
        events.extend(timeline)

        for first, second in zip(timeline, timeline[1:]):
            transition = first[1] + " -> " + second[1]
            transitions[transition].append(
                second[3] - first[3]
            )

    with OUTPUT.open(
        "w", encoding="utf-8-sig", newline=""
    ) as file:
        writer = csv.writer(file, delimiter=";")
        writer.writerow([
            "case_id", "activity", "timestamp"
        ])
        writer.writerows(row[:3] for row in events)

    ranked = sorted(
        transitions.items(),
        key=lambda item: mean(item[1]),
        reverse=True
    )

    print("\nСАМЫЕ ДЛИТЕЛЬНЫЕ ПЕРЕХОДЫ")

    for name, durations in ranked[:5]:
        print(f"{name}")
        print(f"Среднее: {mean(durations):.3f} сек.")
        print(f"Максимум: {max(durations):.3f} сек.")
        print(f"Повторений: {len(durations)}\n")

    print(f"Всего событий: {len(events)}")
    print(f"Файл: {OUTPUT}")


if __name__ == "__main__":
    run()
