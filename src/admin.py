import sqlite3

from src.dialogue import DB


def show_dashboard():
    if not DB.exists():
        print("Обращений пока нет.")
        return

    with sqlite3.connect(DB) as connection:
        tables = {
            row[0] for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
        }

        print("=" * 50)
        print("МГТУ Sport AI — панель администратора")
        print("=" * 50)

        print("\nЗАЯВКИ НА ТРЕНИРОВКИ")

        if "requests" in tables:
            rows = connection.execute(
                "SELECT id, sport, status FROM requests"
            ).fetchall()

            for number, sport, status in rows:
                print(f"Заявка №{number}")
                print(f"Вид спорта: {sport}")
                print(f"Статус: {status}\n")

            print(f"Всего заявок: {len(rows)}")
        else:
            print("Заявок нет.")

        print("\nЖАЛОБЫ")

        if "complaints" in tables:
            rows = connection.execute(
                "SELECT id, message, status FROM complaints"
            ).fetchall()

            for number, message, status in rows:
                print(f"Жалоба №{number}")
                print(f"Сообщение: {message}")
                print(f"Статус: {status}\n")

            print(f"Всего жалоб: {len(rows)}")
        else:
            print("Жалоб нет.")


def show_escalations():
    print("\nСЛОЖНЫЕ ОБРАЩЕНИЯ")

    if not DB.exists():
        print("Обращений нет.")
        return

    with sqlite3.connect(DB) as connection:
        exists = connection.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type='table' AND name='escalations'"
        ).fetchone()

        if not exists:
            print("Обращений нет.")
            return

        rows = connection.execute(
            "SELECT id, message, status FROM escalations"
        ).fetchall()

        for number, message, status in rows:
            print(f"Обращение №{number}")
            print(f"Вопрос: {message}")
            print(f"Статус: {status}\\n".replace("\\n", "\n"))

        print(f"Всего сложных обращений: {len(rows)}")


if __name__ == "__main__":
    show_dashboard()

    show_escalations()
