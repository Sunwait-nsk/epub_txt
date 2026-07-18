"""
Скрипт для конвертации epub в txt.
Извлекает текст из всех HTML/XHTML файлов внутри epub-архива,
сохраняя структуру абзацев и заголовков.

Использование:
    python epub_to_txt.py <путь_к_epub>
    python epub_to_txt.py  (конвертирует Golovachev_V._Glyuk.epub по умолчанию)
"""

import zipfile
import os
import re
from bs4 import BeautifulSoup
from xml.etree import ElementTree as ET


def get_opf_spine(epub_zip):
    """Читает content.opf и возвращает список HTML-файлов в порядке чтения (spine)."""
    # Читаем content.opf
    opf_data = epub_zip.read("content.opf").decode("utf-8")

    # Парсим manifest: id -> href
    manifest = {}
    for match in re.finditer(r'<item\s+id="([^"]+)"\s+href="([^"]+)"', opf_data):
        item_id, href = match.groups()
        manifest[item_id] = href

    # Парсим spine: порядок idref
    spine_ids = []
    for match in re.finditer(r'<itemref\s+idref="([^"]+)"', opf_data):
        spine_ids.append(match.group(1))

    # Собираем файлы в порядке spine
    spine_files = []
    for item_id in spine_ids:
        if item_id in manifest:
            spine_files.append(manifest[item_id])

    return spine_files


def extract_text_from_html(html_content):
    """Извлекает текст из HTML/XHTML содержимого, сохраняя заголовки и абзацы."""
    soup = BeautifulSoup(html_content, "html.parser")

    # Убираем script и style
    for tag in soup(["script", "style"]):
        tag.decompose()

    lines = []

    for element in soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6", "p", "div", "br", "li"]):
        if element.name in ("h1", "h2", "h3", "h4", "h5", "h6"):
            text = element.get_text(strip=True)
            if text:
                # Заголовки выделяем заглавными и отделяем пустой строкой
                lines.append("")
                lines.append(text.upper())
                lines.append("")
        elif element.name == "p":
            text = element.get_text(strip=True)
            if text:
                lines.append(text)
                lines.append("")  # Пустая строка после абзаца
        elif element.name == "br":
            lines.append("")

    # Убираем двойные пустые строки
    result = "\n".join(lines)
    result = re.sub(r"\n{3,}", "\n\n", result)
    return result.strip()


def epub_to_txt(epub_path, output_path=None):
    """Конвертирует epub-файл в txt."""
    if not os.path.exists(epub_path):
        print(f"Файл не найден: {epub_path}")
        return

    # Если output не указан — кладём рядом с epub, с расширением .txt
    if output_path is None:
        output_path = os.path.splitext(epub_path)[0] + ".txt"

    with zipfile.ZipFile(epub_path, "r") as epub_zip:
        # Получаем порядок HTML-файлов из OPF
        spine_files = get_opf_spine(epub_zip)

        # Если не удалось распарсить OPF — берём все html/xhtml файлы
        if not spine_files:
            spine_files = [
                n for n in epub_zip.namelist()
                if n.endswith(".html") or n.endswith(".xhtml")
            ]

        all_text_parts = []

        for html_file in spine_files:
            try:
                html_content = epub_zip.read(html_file).decode("utf-8")
            except KeyError:
                print(f"Файл {html_file} не найден в архиве, пропуск.")
                continue

            text = extract_text_from_html(html_content)
            if text:
                all_text_parts.append(text)

    full_text = "\n\n".join(all_text_parts)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(full_text)

    print(f"Готово! Сохранено в: {output_path}")
    print(f"Размер текста: {len(full_text)} символов")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        epub_file = sys.argv[1]
    else:
        epub_file = os.path.join(os.path.dirname(__file__), "Golovachev_V._Glyuk.epub")

    epub_to_txt(epub_file)
