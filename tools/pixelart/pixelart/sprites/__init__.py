"""All sprites, keyed by the Swift `PixelSpriteKind` raw value."""

from . import accessories, ui, weather


def all_sprites() -> dict[str, list[str]]:
    sprites: dict[str, list[str]] = {}
    for module in (weather, ui, accessories):
        for name, grid in module.SPRITES.items():
            if name in sprites:
                raise ValueError(f"sprite {name!r} is defined twice")
            sprites[name] = grid
    return sprites
