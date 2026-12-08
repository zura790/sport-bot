import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin


SOURCES = {
    "schedule": "https://sport.bmstu.ru/fv/students/raspisanie",
    "pool": "https://sport.bmstu.ru/sk/basseyn",
    "kendo": "https://sport.bmstu.ru/baumankan/schedule",
    "news": "https://sport.bmstu.ru/sk",
    "sections": "https://sport.bmstu.ru/fv/students/seksii",
    "teams": "https://sport.bmstu.ru/fv/students/sbornye-komandy",
    "prices": "https://sport.bmstu.ru/sk/preyskurant",
    "credit": "https://sport.bmstu.ru/fv/students/zachet"
}


def get_web_information(topic):
    """Получает информацию с официального сайта МГТУ."""

    if topic not in SOURCES:
        return "Источник информации не найден."

    url = SOURCES[topic]

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(
            response.content, "html.parser"
        )

        for tag in soup(["script", "style", "nav", "footer"]):
            tag.decompose()

        links = []

        for link in soup.find_all("a", href=True):
            name = link.get_text(" ", strip=True)

            if "расписание" in name.lower():
                address = urljoin(url, link["href"])
                links.append(f"{name}: {address}")

        text = soup.get_text(separator="\n", strip=True)

        return (
            f"Источник: {url}\n\n"
            + text[:16000]
            + "\n\nСсылки на расписания:\n"
            + "\n".join(links)
        )

    except requests.RequestException:
        return "Официальный сайт временно недоступен."


if __name__ == "__main__":
    print(get_web_information("pool"))
