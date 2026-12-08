import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
KNOWLEDGE_PATH = BASE_DIR / "data" / "knowledge.json"


def load_knowledge():
    """Загружает базу знаний из JSON-файла."""
    with open(KNOWLEDGE_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def find_answer(message, knowledge):
    """Ищет подходящий ответ по ключевым словам."""
    message = message.lower().replace("ё", "е")
    best_entry = None
    best_score = 0

    for entry in knowledge:
        keywords = entry["keywords"]

        if not keywords:
            continue

        matches = sum(
            1 for word in keywords
            if word.lower().replace("ё", "е") in message
        )

        score = matches / len(keywords)

        if score > best_score:
            best_score = score
            best_entry = entry

    if best_score < 0.3:
        return None, best_score

    return best_entry, best_score


if __name__ == "__main__":
    knowledge = load_knowledge()
    print(f"База знаний загружена: {len(knowledge)} записей.")
