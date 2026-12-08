from io import BytesIO

import pdfplumber

from src.documents import find_documents, download


SPORTS = {
    "баскетбол": "баскетбол",
    "волейбол": "волейбол",
    "футбол": "футбол",
    "бокс": "бокс",
    "плавание": "плаван",
    "водное поло": "водн",
    "теннис": "теннис",
    "борьба": "борьб",
    "фехтование": "фехтован",
    "легкая атлетика": "легкая атлет"
}

DAYS = [
    "Понедельник",
    "Вторник",
    "Среда",
    "Четверг",
    "Пятница",
    "Суббота",
    "Воскресенье"
]


def normalize(text):
    return " ".join(
        text.lower().replace("ё", "е").split()
    )


def detect_sports(question):
    text = normalize(question)

    return [
        sport for sport, keyword in SPORTS.items()
        if keyword in text
    ]


def search_schedule(question):
    sports = detect_sports(question)

    if not sports:
        return "Уточните интересующий вид спорта."

    results = []
    errors = []

    for url, name in find_documents().items():

        if "сборн" not in name.lower():
            continue

        try:
            with pdfplumber.open(
                BytesIO(download(url))
            ) as pdf:

                for number, page in enumerate(
                    pdf.pages, start=1
                ):

                    for table in page.extract_tables():

                        current_sport = ""
                        header_ok = False

                        for raw_row in table:

                            row = [
                                " ".join((c or "").split())
                                for c in raw_row
                            ]

                            filled = [
                                c for c in row if c
                            ]

                            if len(filled) == 1:
                                current_sport = normalize(
                                    filled[0]
                                )
                                header_ok = False
                                continue

                            if len(row) != 9:
                                continue

                            if normalize(row[0]).startswith(
                                "ф.и.о"
                            ):
                                prefixes = [
                                    "понед", "втор", "сред",
                                    "четвер", "пятниц",
                                    "суббот", "воскрес"
                                ]

                                header_ok = all(
                                    normalize(cell).startswith(prefix)
                                    for cell, prefix in zip(
                                        row[2:], prefixes
                                    )
                                )
                                continue

                            if not header_ok:
                                continue

                            if current_sport not in sports:
                                continue

                            if not row[0] or not row[1]:
                                continue

                            lines = [
                                current_sport.upper(),
                                f"Тренер: {row[0]}",
                                f"Место: {row[1]}"
                            ]

                            for day, value in zip(
                                DAYS, row[2:]
                            ):
                                if value:
                                    lines.append(
                                        f"{day}: {value}"
                                    )

                            if len(lines) == 3:
                                continue

                            lines.extend([
                                f"Документ: {name}",
                                f"Страница: {number}",
                                f"Источник: {url}"
                            ])

                            results.append(
                                "\n".join(lines)
                            )

        except Exception:
            errors.append(
                f"Не удалось прочитать: {name}"
            )

    if not results:
        return (
            "Подтвержденный ответ в расписании "
            "сборных не найден.\n"
            "https://sport.bmstu.ru/fv/students/raspisanie"
        )

    return (
        "Опубликованное недельное расписание сборных.\n"
        "Уточняйте условия участия и изменения графика.\n\n"
        + "\n\n".join(results + errors)
    )


if __name__ == "__main__":
    print(search_schedule("Баскетбол"))
