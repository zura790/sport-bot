from uuid import uuid4

from src.knowledge import load_knowledge
from src.agent import handle
from src.logger import add_event, report


from src.dialogue import Dialogue


def main():
    dialogue = Dialogue()
    knowledge = load_knowledge()

    print("=" * 50)
    print("МГТУ Sport AI")
    print("Помощник спортивного клуба")
    print("Учебная демонстрационная версия")
    print("=" * 50)
    print("/report — статистика обращений")
    print("/exit — выход")

    while True:
        message = input("\nВы: ")
        command = message.strip().lower()

        if command == "/exit":
            print("Бот: До свидания!")
            break

        if command == "/report":
            print(report())
            continue

        case_id = str(uuid4())

        answer, category, action = dialogue.handle(message, knowledge)

        add_event(category, action, case_id)

        print(f"\nБот: {answer}")
        print(f"Категория: {category}")
        print(f"Действие: {action}")
        print(f"Номер обращения: {case_id}")


if __name__ == "__main__":
    main()
