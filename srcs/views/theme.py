from typing import TypeAlias


Color: TypeAlias = tuple[int, int, int]
BackgroundPreset: TypeAlias = tuple[str, Color, Color, Color]

BACKGROUND_PRESETS: tuple[BackgroundPreset, ...] = (
    ("Midnight", (15, 15, 25), (50, 80, 255), (30, 40, 110)),
    ("Ocean", (8, 26, 45), (45, 160, 220), (20, 65, 105)),
    ("Forest", (12, 32, 24), (90, 190, 115), (35, 90, 55)),
    ("Sunset", (38, 20, 30), (245, 120, 70), (115, 45, 65)),
)
