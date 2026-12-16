"""Draw and animate a heart made from "I love you" in 20 languages.

Run with: python love_heart.py
Uses only Python's standard library (turtle and tkinter).
"""

from __future__ import annotations

import math
import random
import tkinter.font as tkfont
import turtle


WINDOW_SIZE = 800
BACKGROUND = "#000000"
HEART_RED = "#f34f58"
HEART_SHADOW = "#791a22"
TITLE = "Love Heart"
FONT_FAMILY = "Arial"
FONT_SIZE = 12
REVEAL_DELAY_MS = 48

LOVE_PHRASES = (
    "Seni seviyorum",             # Turkish
    "Te amo",                     # Spanish
    "Je t'aime",                  # French
    "Ti amo",                     # Italian
    "Eu te amo",                  # Portuguese
    "Я тебя люблю",               # Russian
    "愛してる",                    # Japanese
    "我爱你",                     # Chinese
    "मैं तुमसे प्यार करता हूँ",     # Hindi
    "Ik hou van jou",             # Dutch
    "Jag älskar dig",             # Swedish
    "Kocham cię",                 # Polish
    "Anh yêu em",                 # Vietnamese
    "Aku cinta kamu",             # Indonesian
    "Я тебе кохаю",               # Ukrainian
    "Ich liebe dich",             # German
    "사랑해",                       # Korean
    "Σ' αγαπώ",                   # Greek
    "ฉันรักคุณ",                    # Thai
    "I love you",                 # English
)


def heart_point(angle: float) -> tuple[float, float]:
    """Return a point on the classic heart curve, with positive y upward."""
    x = 16 * math.sin(angle) ** 3
    y = (
        13 * math.cos(angle)
        - 5 * math.cos(2 * angle)
        - 2 * math.cos(3 * angle)
        - math.cos(4 * angle)
    )
    return x, y


def horizontal_crossings(
    polygon: list[tuple[float, float]],
    y: float,
) -> list[float]:
    """Find the x-coordinates where a horizontal scan line meets the heart."""
    crossings: list[float] = []
    previous = polygon[-1]
    for current in polygon:
        x1, y1 = previous
        x2, y2 = current
        if (y1 <= y < y2) or (y2 <= y < y1):
            fraction = (y - y1) / (y2 - y1)
            crossings.append(x1 + fraction * (x2 - x1))
        previous = current
    return sorted(crossings)


def make_layout(
    screen: turtle.TurtleScreen,
    font: tkfont.Font,
) -> list[tuple[float, float, str]]:
    scale = WINDOW_SIZE * 0.82 / 32
    polygon = []
    for step in range(720):
        angle = 2 * math.pi * step / 720
        x, y = heart_point(angle)
        polygon.append((x * scale, y * scale))

    top = max(y for _, y in polygon) - FONT_SIZE * 0.7
    bottom = min(y for _, y in polygon) + FONT_SIZE * 0.7
    row_gap = 20
    text_gap = 8
    phrase_order = list(LOVE_PHRASES)
    random.Random(47).shuffle(phrase_order)
    phrase_index = 0
    placements: list[tuple[float, float, str]] = []

    row = top
    while row >= bottom:
        crossings = horizontal_crossings(polygon, row)
        for index in range(0, len(crossings) - 1, 2):
            left, right = crossings[index], crossings[index + 1]
            segment_width = right - left
            if segment_width < font.measure("Ti amo") + text_gap:
                continue

            words: list[tuple[str, int]] = []
            occupied = 0
            skipped = 0
            while occupied < segment_width:
                phrase = phrase_order[phrase_index % len(phrase_order)]
                phrase_index += 1
                phrase_width = font.measure(phrase)
                if phrase_width > segment_width - text_gap:
                    skipped += 1
                    if skipped >= len(phrase_order):
                        break
                    continue
                if occupied + phrase_width > segment_width:
                    break
                words.append((phrase, phrase_width))
                occupied += phrase_width + text_gap
                skipped = 0

            if not words:
                continue

            occupied -= text_gap
            x = left + (segment_width - occupied) / 2
            for phrase, phrase_width in words:
                placements.append((x + phrase_width / 2, row, phrase))
                x += phrase_width + text_gap
        row -= row_gap

    return placements


def main() -> None:
    screen = turtle.Screen()
    screen.setup(WINDOW_SIZE, WINDOW_SIZE)
    screen.bgcolor(BACKGROUND)
    screen.title(TITLE)
    screen.tracer(0, 0)

    measured_font = tkfont.Font(
        root=screen._root,
        family=FONT_FAMILY,
        size=FONT_SIZE,
        weight="bold",
    )
    font_spec = (FONT_FAMILY, FONT_SIZE, "bold")
    placements = make_layout(screen, measured_font)

    pen = turtle.Turtle(visible=False)
    pen.speed(0)
    pen.penup()

    def reveal(index: int = 0) -> None:
        if index >= len(placements):
            return

        x, y, phrase = placements[index]
        pen.goto(x + 1, y - 1)
        pen.color(HEART_SHADOW)
        pen.write(phrase, align="center", font=font_spec)
        pen.goto(x, y)
        pen.color(HEART_RED)
        pen.write(phrase, align="center", font=font_spec)
        screen.update()
        screen.ontimer(lambda: reveal(index + 1), REVEAL_DELAY_MS)

    screen.ontimer(reveal, 450)
    screen.mainloop()


if __name__ == "__main__":
    main()

