"""Создание аватара для репозитория epub_txt."""
from PIL import Image, ImageDraw, ImageFont
import os

def create_avatar():
    width, height = 1200, 630
    img = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(img)

    # Градиентный фон (синий)
    for y in range(height):
        r = int(26 * (1 - y / height) + 15 * (y / height))
        g = int(33 * (1 - y / height) + 52 * (y / height))
        b = int(46 * (1 - y / height) + 96 * (y / height))
        draw.line([(0, y), (width, y)], fill=(r, g, b))

    # Декоративные круги
    draw.ellipse([100 - 200, 100 - 200, 100 + 200, 100 + 200], fill=(233, 69, 96, 25))
    draw.ellipse([1100 - 250, 530 - 250, 1100 + 250, 530 + 250], fill=(15, 52, 96, 50))

    # Книга
    draw.rounded_rectangle([550, 150, 650, 290], radius=5, fill=(233, 69, 96))
    draw.rounded_rectangle([555, 155, 645, 285], radius=3, fill=(26, 26, 46))
    # Страницы
    for i, w in enumerate([50, 40, 45, 50, 35, 42, 50, 38, 45]):
        y = 170 + i * 12
        draw.rectangle([580, y, 580 + w, y + 3], fill=(255, 255, 255, 150))

    # Стрелка
    draw.polygon([(680, 200), (720, 220), (680, 240)], fill=(255, 107, 107))
    draw.rectangle([725, 215, 755, 225], fill=(255, 107, 107))

    # TXT иконка
    draw.rounded_rectangle([760, 150, 840, 260], radius=5, fill=(15, 52, 96))
    draw.rounded_rectangle([765, 155, 835, 255], radius=3, fill=(26, 26, 46))

    # Шрифт
    try:
        font_bold = ImageFont.truetype("arialbd.ttf", 72)
        font_reg = ImageFont.truetype("arial.ttf", 32)
        font_small = ImageFont.truetype("arial.ttf", 20)
        font_url = ImageFont.truetype("arial.ttf", 18)
    except OSError:
        font_bold = ImageFont.load_default()
        font_reg = font_bold
        font_small = font_bold
        font_url = font_bold

    # Заголовок
    draw.text((600, 380), "EPUB → TXT", font=font_bold, fill=(255, 255, 255), anchor="mm")
    draw.text((600, 430), "Конвертер электронных книг", font=font_reg, fill=(233, 69, 96), anchor="mm")
    draw.text((600, 480), "Python • BeautifulSoup • CLI", font=font_small, fill=(255, 255, 255, 200), anchor="mm")

    # Линия
    draw.line([(200, 350), (1000, 350)], fill=(233, 69, 96), width=2)

    # URL
    draw.text((600, 580), "github.com/Sunwait-nsk/epub_txt", font=font_url, fill=(255, 255, 255, 150), anchor="mm")

    out_path = os.path.join(os.path.dirname(__file__), "avatar.png")
    img.save(out_path, "PNG")
    print(f"Сохранено: {out_path}")

if __name__ == "__main__":
    create_avatar()
