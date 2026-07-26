"""
Генерация 8 портретов с разными причёсками через Replicate API.
Сохраняет лицо, позу, фон — меняет только причёску.

Установка зависимостей:
    pip install replicate Pillow requests

Получение API-ключа:
    1. Зарегистрируйтесь на https://replicate.com
    2. Перейдите в https://replicate.com/account/api-tokens
    3. Создайте токен и скопируйте его
    4. Вставьте токен в переменную REPLICATE_API_TOKEN ниже
       или задайте через переменную окружения REPLICATE_API_TOKEN
"""

import os
import sys
import base64
import time
import replicate
import requests
from pathlib import Path
from PIL import Image
from io import BytesIO


# ============================================================
# НАСТРОЙКИ — измени только эти переменные
# ============================================================

# API-токен Replicate (получи на https://replicate.com/account/api-tokens)
REPLICATE_API_TOKEN = os.environ.get("REPLICATE_API_TOKEN", "ВСТАВЬ_СЮДА_СВОЙ_ТОКЕН")

# Путь к исходному фото
INPUT_IMAGE_PATH = "photo.jpg"

# Выходной файл сетки
OUTPUT_GRID = "portraits_grid.jpg"

# Количество вариантов
NUM_VARIANTS = 8

# Негативный промпт (чего избегать)
NEGATIVE_PROMPT = (
    "cartoon, anime, illustration, painting, drawing, sketch, "
    "deformed, distorted, disfigured, bad anatomy, wrong anatomy, "
    "extra limbs, missing limbs, floating limbs, mutated hands, "
    "poorly drawn hands, poorly drawn face, mutation, blurry, "
    "low quality, low resolution, watermark, text, logo, signature, "
    "ugly, duplicate, morbid, out of frame, extra fingers, "
    "bad proportions, cropped head, cross-eyed"
)

# Промпт-шаблон: {hairstyle} подставляется из списка
PROMPT_TEMPLATE = (
    "Photo of a middle-aged woman with {hairstyle}. "
    "Realistic photograph, natural daylight, neutral light background, "
    "same pose facing camera, same navy blue t-shirt with white print, "
    "same blue chair, same room with green plant on the left, "
    "professional portrait photo, sharp focus, natural skin texture, "
    "no makeup changes, no filter, photorealistic, 85mm lens"
)

# 8 разных причёсок
HAIRSTYLES = [
    "short layered bob haircut, chin length, with side parting",
    "long straight hair reaching below shoulders, center parting",
    "medium length wavy hair, shoulder length, tousled texture",
    "high ponytail with loose strands framing the face",
    "medium-length hair styled in loose curls, swept to one side",
    "short pixie cut with wispy bangs",
    "medium-length hair with straight bangs, tucked behind ears",
    "long hair pulled into a low messy bun with face-framing tendrils",
]


# ============================================================
# ОСНОВНОЙ КОД
# ============================================================

def load_image_as_base64(image_path: str) -> str:
    """Загружает изображение и кодирует в base64."""
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def generate_portrait(image_base64: str, hairstyle: str, index: int) -> str:
    """
    Генерирует один портрет с указанной причёской через Replicate API.
    Возвращает URL результата.
    """
    prompt = PROMPT_TEMPLATE.format(hairstyle=hairstyle)
    print(f"\n[{index + 1}/{NUM_VARIANTS}] Причёска: {hairstyle}")

    # Используем IP-Adapter FaceID Plus v2 — лучшая модель для сохранения лица
    output = replicate.run(
        "lucataco/ip-adapter-faceid-plusv2-sdxl:906a648f6b122f68cd0484dfc47df22b8a755737a01608aa3de8c5d2f8887452",
        input={
            "image": f"data:image/jpeg;base64,{image_base64}",
            "prompt": prompt,
            "negative_prompt": NEGATIVE_PROMPT,
            "width": 768,
            "height": 1024,
            "num_outputs": 1,
            "guidance_scale": 7.0,
            "num_inference_steps": 30,
            "seed": 42 + index,  # Фиксированный seed для воспроизводимости
        }
    )

    # output — это список URL сгенерированных изображений
    if output and len(output) > 0:
        url = output[0]
        print(f"  → Получено: {url[:80]}...")
        return url
    else:
        print(f"  ✗ Ошибка: пустой ответ от API")
        return None


def download_image(url: str, save_path: str) -> bool:
    """Скачивает изображение по URL."""
    try:
        response = requests.get(url, timeout=120)
        response.raise_for_status()
        with open(save_path, "wb") as f:
            f.write(response.content)
        return True
    except Exception as e:
        print(f"  ✗ Ошибка скачивания: {e}")
        return False


def create_grid(image_paths: list, output_path: str, cols: int = 4):
    """
    Соберает изображения в сетку rows x cols.
    """
    images = []
    for path in image_paths:
        if path and Path(path).exists():
            img = Image.open(path)
            images.append(img)

    if not images:
        print("✗ Нет изображений для создания сетки!")
        return

    # Определяем размер одной ячейки (по самому большому изображению)
    max_w = max(img.width for img in images)
    max_h = max(img.height for img in images)

    rows = (len(images) + cols - 1) // cols
    grid_w = max_w * cols
    grid_h = max_h * rows

    grid = Image.new("RGB", (grid_w, grid_h), (255, 255, 255))

    for i, img in enumerate(images):
        row = i // cols
        col = i % cols
        x = col * max_w + (max_w - img.width) // 2
        y = row * max_h + (max_h - img.height) // 2
        grid.paste(img, (x, y))

    grid.save(output_path, quality=95)
    print(f"\n✓ Сетка сохранена: {output_path} ({grid_w}x{grid_h})")


def main():
    # Проверяем токен
    if REPLICATE_API_TOKEN == "ВСТАВЬ_СЮДА_СВОЙ_ТОКЕН":
        print("✗ ОШИБКА: Вставь свой API-токен Replicate в переменную REPLICATE_API_TOKEN")
        print("  1. Зарегистрируйся на https://replicate.com")
        print("  2. Перейди на https://replicate.com/account/api-tokens")
        print("  3. Создай токен и вставь его в скрипт или задай через переменную окружения:")
        print('     set REPLICATE_API_TOKEN=replicate_token_xxx')
        sys.exit(1)

    # Проверяем входное изображение
    if not Path(INPUT_IMAGE_PATH).exists():
        print(f"✗ Файл не найден: {INPUT_IMAGE_PATH}")
        print("  Положи исходное фото рядом со скриптом или измени путь в INPUT_IMAGE_PATH")
        sys.exit(1)

    print("=" * 60)
    print("  Генерация 8 портретов с разными причёсками")
    print("  Модель: IP-Adapter FaceID Plus v2 (SDXL)")
    print("=" * 60)

    # Кодируем исходное фото
    print(f"\nЗагрузка исходного фото: {INPUT_IMAGE_PATH}")
    image_b64 = load_image_as_base64(INPUT_IMAGE_PATH)
    print(f"  Размер base64: {len(image_b64) // 1024} KB")

    # Генерируем 8 вариантов
    result_urls = []
    local_paths = []

    for i, hairstyle in enumerate(HAIRSTYLES):
        url = generate_portrait(image_b64, hairstyle, i)
        result_urls.append(url)

        if url:
            filename = f"portrait_{i + 1}.jpg"
            if download_image(url, filename):
                local_paths.append(filename)
                print(f"  → Сохранено: {filename}")
            else:
                local_paths.append(None)
        else:
            local_paths.append(None)

        # Небольшая задержка чтобы не перегружать API
        if i < len(HAIRSTYLES) - 1:
            time.sleep(2)

    # Собираем сетку
    print("\n" + "=" * 60)
    print("  Сборка сетки 2×4")
    print("=" * 60)
    create_grid(local_paths, OUTPUT_GRID, cols=4)

    # Итог
    success_count = sum(1 for p in local_paths if p)
    print(f"\n{'=' * 60}")
    print(f"  Готово! Успешно: {success_count}/{NUM_VARIANTS}")
    print(f"  Сетка: {OUTPUT_GRID}")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
