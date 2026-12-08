from io import BytesIO
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader
from openpyxl import load_workbook

from src.web_search import SOURCES


ALLOWED_HOSTS = {
    "sport.bmstu.ru",
    "s3-oris.bmstu.ru"
}


def download(url):
    address = urlparse(url)

    if (
        address.scheme != "https"
        or address.hostname not in ALLOWED_HOSTS
    ):
        raise ValueError("Недопустимый источник")

    with requests.get(
        url, timeout=30, stream=True,
        allow_redirects=False
    ) as response:
        response.raise_for_status()

        if response.status_code != 200:
            raise ValueError("Не удалось загрузить файл")

        content = bytearray()

        for chunk in response.iter_content(65536):
            content.extend(chunk)

            if len(content) > 10 * 1024 * 1024:
                raise ValueError("Файл слишком большой")

        return bytes(content)


def find_documents():
    url = SOURCES["schedule"]
    soup = BeautifulSoup(download(url), "html.parser")
    documents = {}

    for link in soup.find_all("a", href=True):
        address = urljoin(url, link["href"])
        parsed = urlparse(address)

        if (
            parsed.scheme == "https"
            and parsed.hostname in ALLOWED_HOSTS
            and parsed.path.lower().endswith((".pdf", ".xlsx"))
        ):
            name = link.get_text(" ", strip=True)

            if "расписани" in name.lower():
                documents[address] = name

    return documents


def read_pdf(content):
    reader = PdfReader(BytesIO(content))

    return "\n".join(
        f"Страница {number}:\n{page.extract_text(extraction_mode="layout") or ''}"
        for number, page in enumerate(reader.pages, start=1)
    )


def read_excel(content):
    workbook = load_workbook(
        BytesIO(content),
        read_only=True,
        data_only=True
    )

    lines = []

    try:
        for sheet in workbook.worksheets:
            lines.append(f"Лист: {sheet.title}")

            for number, row in enumerate(
                sheet.iter_rows(
                    max_row=min(sheet.max_row or 3000, 3000),
                    max_col=min(sheet.max_column or 80, 80),
                    values_only=True
                ),
                start=1
            ):
                if any(value is not None for value in row):
                    values = [
                        str(v) if v is not None else ""
                        for v in row
                    ]

                    lines.append(
                        f"Строка {number}: " + " | ".join(values)
                    )
    finally:
        workbook.close()

    return "\n".join(lines)


def read_document(url):
    content = download(url)
    path = urlparse(url).path.lower()

    if path.endswith(".pdf"):
        return read_pdf(content)

    if path.endswith(".xlsx"):
        return read_excel(content)

    raise ValueError("Неподдерживаемый формат")


if __name__ == "__main__":
    documents = find_documents()

    print(f"Найдено документов: {len(documents)}")

    for url, name in documents.items():
        print("\n" + "=" * 50)
        print(name)
        print("Источник:", url)

        try:
            text = read_document(url)
            print(f"Извлечено символов: {len(text)}")
            print(text[:1500])
        except Exception as error:
            print("Ошибка чтения:", error)
