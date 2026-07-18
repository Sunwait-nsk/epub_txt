# epub_to_txt

Скрипт для конвертации epub-файлов в txt.

## Установка

```bash
pip install -r requirements.txt
```

## Использование

```bash
# Конвертация конкретного файла
python epub_to_txt.py book.epub

# С указанием выходного файла
python epub_to_txt.py book.epub output.txt

# Конвертация файла по умолчанию (Golovachev_V._Glyuk.epub)
python epub_to_txt.py
```

## Как это работает

1. Распаковывает epub как zip-архив
2. Читает `content.opf` для определения порядка глав
3. Извлекает текст из HTML/XHTML через BeautifulSoup
4. Сохраняет txt-файл рядом с epub или по указанному пути

## Зависимости

- Python 3.6+
- beautifulsoup4
