"""All sprites, keyed by the Swift `PixelSpriteKind` raw value.

A sprite is a square grid of palette characters (16x16 for icons, 32x32 for accessories) plus an
optional palette of its own that overrides palette.py for that sprite only.
"""

from dataclasses import dataclass, field

from . import accessories, ui, weather


@dataclass(frozen=True)
class Sprite:
    grid: list[str]
    palette: dict = field(default_factory=dict)

    @property
    def size(self) -> int:
        return len(self.grid)


def all_sprites() -> dict[str, Sprite]:
    sprites: dict[str, Sprite] = {}
    for module in (weather, ui, accessories):
        for name, value in module.SPRITES.items():
            if name in sprites:
                raise ValueError(f"sprite {name!r} is defined twice")
            grid, palette = value if isinstance(value, tuple) else (value, {})
            sprites[name] = Sprite(grid, palette)
    return sprites
