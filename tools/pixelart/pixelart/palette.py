"""The shared pixel palette.

One character per colour, so sprites can be written as 16x16 text grids. The first block matches
the colours the Swift code used to paint by hand, so existing art keeps its look. The second block
is extra shading ramps used by the weather sprites.

'A' is special: it is not a colour. It marks the tint layer, which the app recolours at runtime.
"""

TINT = "A"
CLEAR = "."

# char -> (r, g, b, a), 0-255
PALETTE = {
    # Outline and neutrals (same as the old Swift palette)
    "K": (0, 0, 0, 217),        # outline, black at 85%
    "S": (0, 0, 0, 89),         # soft shadow, black at 35%
    "W": (255, 255, 255, 255),
    "L": (204, 204, 214, 255),  # light grey
    "D": (33, 33, 46, 255),     # near-black
    # Accessory colours (same as the old Swift palette)
    "R": (227, 56, 64, 255),
    "r": (148, 26, 41, 255),
    "O": (255, 143, 33, 255),
    "Y": (255, 217, 61, 255),
    "g": (219, 166, 46, 255),
    "G": (77, 199, 92, 255),
    "B": (56, 120, 235, 255),
    "b": (31, 61, 148, 255),
    "C": (158, 224, 255, 128),  # glass
    "M": (158, 87, 224, 255),
    "P": (255, 133, 194, 255),
    "N": (148, 89, 46, 255),
    "n": (92, 51, 26, 255),
    # Weather shading ramps (new)
    "k": (52, 40, 70, 255),     # warm dark outline for weather art
    "w": (255, 250, 214, 255),  # sun highlight
    "o": (232, 96, 38, 255),    # deep orange (sun rim)
    "c": (150, 214, 255, 255),  # light blue (drops, ice)
    "s": (178, 196, 222, 255),  # cloud shade
    "t": (128, 140, 168, 255),  # storm cloud mid
    "u": (86, 94, 122, 255),    # storm cloud dark
    "f": (220, 226, 236, 255),  # fog band
    "m": (255, 240, 176, 255),  # moon face
    "e": (222, 196, 120, 255),  # moon crater / shade
}


def rgba(char: str):
    """Colour for a palette character, or None for clear and tint pixels."""
    if char in (CLEAR, TINT):
        return None
    return PALETTE[char]


def known_chars():
    return set(PALETTE) | {TINT, CLEAR}
