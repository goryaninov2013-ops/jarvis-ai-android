#!/usr/bin/env python3
"""Build a short Jarvis AI promo video with generated scenes and Russian TTS."""
import argparse
import os
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 720
BG = (5, 12, 27)
CYAN = (53, 220, 255)
WHITE = (235, 246, 255)
MUTED = (130, 170, 190)


def font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for item in candidates:
        if os.path.exists(item):
            return ImageFont.truetype(item, size)
    return ImageFont.load_default()


def make_scene(path, eyebrow, headline, detail, number):
    image = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(image)
    # Subtle HUD grid and glowing rings.
    for x in range(0, W, 64):
        draw.line((x, 0, x, H), fill=(10, 28, 48), width=1)
    for y in range(0, H, 64):
        draw.line((0, y, W, y), fill=(10, 28, 48), width=1)
    cx, cy = 965, 345
    for radius, color, width in [(245, (12, 65, 92), 3), (190, CYAN, 2),
                                  (135, (20, 105, 145), 2), (78, CYAN, 3)]:
        draw.ellipse((cx-radius, cy-radius, cx+radius, cy+radius), outline=color, width=width)
    draw.ellipse((cx-48, cy-48, cx+48, cy+48), fill=(10, 65, 90), outline=CYAN, width=4)
    draw.text((cx, cy), "J", font=font(54, True), fill=WHITE, anchor="mm")
    draw.text((84, 105), "JARVIS AI  /  ANDROID", font=font(24, True), fill=CYAN)
    draw.text((84, 205), eyebrow.upper(), font=font(23, True), fill=MUTED)
    draw.multiline_text((84, 270), headline, font=font(57, True), fill=WHITE, spacing=12)
    draw.multiline_text((88, 470), detail, font=font(27), fill=CYAN, spacing=10)
    draw.line((84, 630, 1196, 630), fill=(25, 82, 108), width=2)
    draw.text((84, 655), "PERSONAL AI ASSISTANT", font=font(18, True), fill=MUTED)
    draw.text((1196, 655), f"{number:02d} / 05", font=font(18, True), fill=CYAN, anchor="ra")
    image.save(path, quality=94)


def run(command):
    subprocess.run(command, check=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--title", default="JARVIS AI")
    parser.add_argument("--narration", default=(
        "Я — Джарвис, твой ИИ-помощник для Андроид. "
        "Помогаю управлять телефоном, работать с файлами, хранить важное "
        "и следить за проектами на ГитХаб. Не просто отвечаю — помогаю действовать."
    ))
    parser.add_argument("--output", default="jarvis-ai-promo.mp4")
    args = parser.parse_args()

    scenes = [
        ("ПЕРСОНАЛЬНЫЙ ИИ", "Знакомься.\nЯ — Джарвис.", "Твой умный помощник на Android."),
        ("УПРАВЛЕНИЕ", "Телефон\nпод контролем.", "Голосовые команды и быстрые действия."),
        ("ФАЙЛЫ И ПАМЯТЬ", "Важное\nвсегда рядом.", "Файлы, заметки, история и контекст."),
        ("РАЗРАБОТКА", "GitHub.\nПроекты. Прогресс.", "Проверка обновлений и помощь разработке."),
        ("JARVIS AI", "Не просто отвечаю.\nПомогаю действовать.", "Твой интеллект. Твои возможности."),
    ]

    with tempfile.TemporaryDirectory() as temp:
        temp = Path(temp)
        scene_paths = []
        for i, (eyebrow, headline, detail) in enumerate(scenes, 1):
            p = temp / f"scene_{i}.png"
            make_scene(p, eyebrow, headline, detail, i)
            scene_paths.append(p)

        concat = temp / "scenes.txt"
        with concat.open("w", encoding="utf-8") as handle:
            for p in scene_paths:
                handle.write(f"file '{p.as_posix()}'\n")
                handle.write("duration 3\n")
            handle.write(f"file '{scene_paths[-1].as_posix()}'\n")

        silent = temp / "visual.mp4"
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
             "-vf", "fps=30,format=yuv420p", "-t", "15", "-an",
             "-c:v", "libx264", "-preset", "medium", "-crf", "20", str(silent)])

        voice = temp / "voice.wav"
        run(["espeak-ng", "-v", "ru", "-s", "168", "-p", "34", "-a", "175",
             "-w", str(voice), args.narration])

        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        run(["ffmpeg", "-y", "-i", str(silent), "-i", str(voice),
             "-f", "lavfi", "-i", "sine=frequency=55:duration=15",
             "-filter_complex",
             "[1:a]adelay=250|250,volume=1.5[v];"
             "[2:a]volume=0.035,afade=t=in:st=0:d=2,afade=t=out:st=12:d=3[m];"
             "[v][m]amix=inputs=2:duration=longest:dropout_transition=0,"
             "apad,atrim=0:15[a]",
             "-map", "0:v", "-map", "[a]", "-t", "15",
             "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
             "-movflags", "+faststart", str(output)])
        print(f"Created {output}")


if __name__ == "__main__":
    main()
