"""Avatar accessory sprites: 32x32, full colour, no tint layer.

Drawn over the user's photo by AvatarView, sized to the detected face (see
ios/docs/avatar-accessories.md for anchors). They're twice the resolution of the UI icons, so
there's room for stitching, ribbing, lens glints and wood grain, while still reading as pixel art.

Each piece is drawn once with numbered ramp characters and then recoloured, which is how the
colour options (red cap, black cap, navy cap...) come from one drawing:

    '1' highlight   '2' base   '3' shade   '4' deep shade / outline
    '5' accent light   '6' accent dark (bands, logos, frames)

Ramp characters are resolved per sprite through its own palette, falling back to palette.py.
"""

from ..canvas import Canvas

S = 32

# -- colour ramps (highlight, base, shade, deep) -------------------------------------------------
RAMPS = {
    "red": ((255, 112, 104), (222, 52, 60), (160, 28, 44), (92, 16, 30)),
    "black": ((96, 98, 112), (52, 54, 66), (32, 33, 42), (14, 14, 20)),
    "navy": ((92, 132, 214), (44, 72, 150), (28, 46, 104), (14, 22, 58)),
    "blue": ((110, 168, 255), (56, 116, 232), (34, 74, 170), (18, 38, 96)),
    "mustard": ((255, 214, 104), (226, 168, 40), (170, 116, 22), (98, 64, 14)),
    "pink": ((255, 176, 214), (240, 112, 170), (186, 64, 124), (110, 30, 72)),
    "tan": ((236, 214, 166), (204, 174, 120), (156, 126, 82), (92, 70, 42)),
    "olive": ((168, 178, 104), (120, 132, 64), (84, 94, 42), (46, 52, 22)),
    "charcoal": ((120, 120, 130), (74, 74, 84), (48, 48, 56), (22, 22, 28)),
    "cream": ((255, 250, 236), (236, 228, 206), (196, 186, 160), (120, 110, 90)),
    "purple": ((196, 150, 255), (150, 92, 228), (100, 56, 170), (56, 28, 100)),
    "gold": ((255, 236, 150), (232, 186, 64), (176, 128, 30), (104, 70, 14)),
    "wood": ((196, 128, 74), (150, 90, 46), (108, 60, 28), (62, 32, 14)),
    "tortoise": ((214, 150, 74), (150, 86, 38), (98, 52, 22), (52, 26, 10)),
}


def ramp(name: str, accent: str | None = None) -> dict:
    a, b, c, d = RAMPS[name]
    pal = {"1": a + (255,), "2": b + (255,), "3": c + (255,), "4": d + (255,)}
    if accent:
        ah, ab, ac, ad = RAMPS[accent]
        pal["5"] = ah + (255,)
        pal["6"] = ac + (255,)
    return pal


def _light_shade(c: Canvas, cx: float, cy: float, rx: float, ry: float):
    """Top-left highlight and bottom-right shade on '2' pixels of a roundish form."""
    for y in range(c.size):
        for x in range(c.size):
            if c.get(x, y) != "2":
                continue
            nx, ny = (x - cx) / max(rx, 1), (y - cy) / max(ry, 1)
            d = nx * 0.7 + ny * 0.7
            if d < -0.55:
                c.set(x, y, "1")
            elif d > 0.45:
                c.set(x, y, "3")


def _ellipse(c: Canvas, cx, cy, rx, ry, ch, ymax=None, ymin=None):
    for y in range(c.size):
        for x in range(c.size):
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1:
                if (ymax is None or y <= ymax) and (ymin is None or y >= ymin):
                    c.set(x, y, ch)


def _ring(c: Canvas, cx, cy, r_out, r_in, ch):
    for y in range(c.size):
        for x in range(c.size):
            d = ((x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2) ** 0.5
            if r_in <= d <= r_out:
                c.set(x, y, ch)


# -- hats ----------------------------------------------------------------------------------------

def party_hat():
    c = Canvas(S)
    apex, base_y, half = (16, 3), 28, 11
    for y in range(apex[1], base_y + 1):
        w = round(half * (y - apex[1]) / (base_y - apex[1]))
        for x in range(16 - w, 16 + w + 1):
            # diagonal candy stripes
            c.set(x, y, "M" if ((x + y) // 4) % 2 == 0 else "P")
    for x, y in [(12, 16), (18, 12), (20, 21), (13, 24), (16, 19), (22, 26), (9, 26)]:
        c.points([(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)], "Y")
    for x in range(16 - half, 16 + half + 1):  # ruffle trim
        c.set(x, base_y, "W" if x % 2 else "L")
        c.set(x, base_y - 1, "W")
    c.outline("D")
    c.disc(16, 3, 2.6, "Y")
    c.disc(15.3, 2.3, 0.8, "W")
    c.points([(14, 1), (18, 1), (13, 3), (19, 3), (15, 0), (17, 0)], "O")
    return c.to_grid()


def cap():
    c = Canvas(S)
    _ellipse(c, 14.5, 22, 11.5, 12, "2", ymax=20)
    _light_shade(c, 12, 14, 10, 8)
    for y in range(11, 21):  # front panel seam
        c.set(14, y, "3")
    c.rect(10, 13, 6, 4, "W")  # logo patch
    c.rect(11, 14, 4, 2, "6")
    c.rect(4, 19, 21, 2, "3")  # sweatband edge
    for x in range(12, 32):  # brim, flat top and darker underside
        c.set(x, 20, "2" if x < 30 else "3")
        c.set(x, 21, "2" if x < 31 else "3")
        if x < 30:
            c.set(x, 22, "3")
        if x < 27:
            c.set(x, 23, "4")
    for x in range(14, 29, 2):  # brim stitching
        c.set(x, 21, "1")
    c.outline("4")
    c.disc(14.5, 9.5, 1.3, "3")  # top button
    return c.to_grid()


def beanie():
    c = Canvas(S)
    _ellipse(c, 16, 24, 13, 15, "2", ymax=21)
    for y in range(9, 22):  # knit ribs
        for x in range(4, 29):
            if c.get(x, y) == "2" and x % 3 == 0:
                c.set(x, y, "3")
    _light_shade(c, 13, 14, 12, 10)
    c.rect(2, 20, 28, 7, "2")  # folded cuff
    for x in range(2, 30):
        for y in range(20, 27):
            c.set(x, y, "3" if x % 2 else "2")
        c.set(x, 20, "1" if x % 2 == 0 else "2")
        c.set(x, 26, "4" if x % 2 else "3")
    c.rect(12, 22, 8, 3, "5")  # woven label
    c.rect(13, 23, 6, 1, "6")
    c.outline("4")
    c.disc(16, 5.5, 3.6, "5")  # pom-pom with speckle
    for x, y in [(15, 4), (17, 6), (14, 6), (18, 4), (16, 7)]:
        c.set(x, y, "6")
    c.set(14, 3, "W")
    return c.to_grid()


def bucket_hat():
    c = Canvas(S)
    _ellipse(c, 16, 16, 8, 8, "2", ymin=8)
    c.rect(8, 14, 16, 7, "2")
    _light_shade(c, 14, 12, 8, 6)
    for x in range(8, 24):  # stitched band
        c.set(x, 17, "3")
        c.set(x, 18, "3" if x % 2 else "1")
    for y in range(21, 27):  # sloped brim
        spread = 6 + (y - 21) * 2
        for x in range(8 - spread, 24 + spread):
            c.set(x, y, "2" if y < 24 else "3")
    for x in range(0, 32, 2):
        c.set(x, 25, "1")  # brim stitch line
    c.outline("4")
    return c.to_grid()


def fedora():
    c = Canvas(S)
    _ellipse(c, 16, 15, 8.5, 7.5, "2", ymin=9)
    c.rect(8, 14, 17, 7, "2")
    for x in range(13, 20):  # soft centre crease along the top
        c.set(x, 9, ".")
    for x in range(14, 19):
        c.set(x, 10, "3")
    _light_shade(c, 14, 12, 8, 6)
    for x in range(8, 24):  # ribbon
        c.set(x, 17, "6")
        c.set(x, 18, "6")
        c.set(x, 19, "4")
    c.rect(19, 16, 3, 4, "5")  # feather
    c.set(20, 15, "5")
    c.set(21, 14, "5")
    for y in range(20, 24):  # brim curling up at the edges
        for x in range(1, 31):
            edge = min(x - 1, 30 - x)
            if y == 20 and edge > 3:
                continue
            if y == 23 and edge < 4:
                continue
            c.set(x, y, "2" if y < 22 else "3")
    c.outline("4")
    return c.to_grid()


# -- glasses -------------------------------------------------------------------------------------

def _glint(c: Canvas, x, y):
    c.points([(x, y), (x + 1, y), (x, y + 1)], "W")


def round_glasses():
    c = Canvas(S)
    for cx in (8, 24):
        _ellipse(c, cx, 16, 6, 6, "C")
        _ring(c, cx, 16, 6.6, 5.4, "g")
        _glint(c, cx - 3, 13)
    for x in range(14, 19):  # keyhole bridge
        c.set(x, 14 if x in (15, 16, 17) else 15, "g")
    c.points([(1, 14), (0, 14), (31, 14), (30, 14)], "g")
    c.replace("g", "Y", where=lambda x, y: y < 13)
    return c.to_grid()


def shades():
    c = Canvas(S)
    for lx in (2, 18):
        for y in range(12, 21):
            shrink = max(0, y - 17)
            for x in range(lx + shrink, lx + 12 - shrink):
                c.set(x, y, "2")
        for x in range(lx - 1, lx + 13):  # heavy brow
            c.set(x, 11, "4")
            c.set(x, 12, "4")
    for x in range(14, 18):
        c.set(x, 13, "4")
    for y in range(13, 21):  # lens gradient, lighter toward the bottom
        for x in range(32):
            if c.get(x, y) == "2":
                c.set(x, y, "4" if y < 15 else ("3" if y < 18 else "2"))
    c.outline("D")
    for lx in (4, 20):
        c.points([(lx, 14), (lx + 1, 14), (lx + 1, 15), (lx + 2, 15), (lx + 2, 16)], "W")
    c.points([(0, 11), (31, 11)], "D")
    return c.to_grid()


def aviators():
    c = Canvas(S)
    for cx in (8.5, 23.5):
        for y in range(11, 23):
            for x in range(32):
                ny = (y + 0.5 - 15.5) / (6.5 if y >= 15 else 4.5)
                nx = (x + 0.5 - cx) / (6 - max(0, y - 18) * 0.9)
                if nx * nx + ny * ny <= 1:
                    c.set(x, y, "2" if y < 15 else ("3" if y < 18 else "4"))
    c.outline("g")
    for x in range(12, 21):  # double bridge
        c.set(x, 11, "g")
    for x in range(14, 19):
        c.set(x, 13, "g")
    c.replace("g", "Y", where=lambda x, y: y <= 11)
    for lx in (5, 20):
        _glint(c, lx, 13)
    return c.to_grid()


def cat_eye():
    c = Canvas(S)
    for lx, flip in ((2, False), (18, True)):
        for y in range(12, 21):
            shrink = max(0, y - 17)
            for x in range(lx + shrink, lx + 12 - shrink):
                c.set(x, y, "C")
    c.outline("2")
    c.outline("2")  # two-pixel acetate frame
    for x, y in [(0, 10), (1, 9), (0, 9), (2, 10), (31, 10), (30, 9), (31, 9), (29, 10)]:  # upswept wings
        c.set(x, y, "2")
    for y in range(32):
        for x in range(32):
            if c.get(x, y) == "2" and (x * 7 + y * 3) % 5 == 0:
                c.set(x, y, "3")  # tortoiseshell mottling
            elif c.get(x, y) == "2" and (x * 3 + y * 5) % 7 == 0:
                c.set(x, y, "1")
    c.outline("4")
    for lx in (4, 20):
        _glint(c, lx, 13)
    return c.to_grid()


def heart_glasses():
    c = Canvas(S)
    for cx in (8, 24):
        c.disc(cx - 2.5, 13.5, 3.2, "P")
        c.disc(cx + 2.5, 13.5, 3.2, "P")
        for y in range(14, 22):
            w = 6 - (y - 14)
            for x in range(cx - w, cx + w + 1):
                c.set(x, y, "P")
    c.replace("P", "C")
    c.outline("R")
    c.replace("C", "P", where=lambda x, y: y >= 17)
    for x in range(14, 19):
        c.set(x, 14, "R")
    for lx in (4, 20):
        _glint(c, lx, 12)
    c.outline("r")
    return c.to_grid()


def monocle():
    c = Canvas(S)
    _ellipse(c, 14, 12, 9, 9, "C")
    _ring(c, 14, 12, 10, 8.4, "g")
    c.replace("g", "Y", where=lambda x, y: x + y < 22)
    _glint(c, 9, 6)
    c.set(10, 8, "W")
    for i, (x, y) in enumerate([(22, 18), (23, 19), (23, 20), (24, 21), (24, 22), (25, 23), (25, 24), (26, 25),
                                (26, 26), (27, 27), (27, 28), (28, 29), (28, 30), (29, 31)]):
        c.set(x, y, "g" if i % 2 else "Y")  # chain
    return c.to_grid()


# -- mouth ---------------------------------------------------------------------------------------

def cigarette():
    c = Canvas(S)
    for x in range(2, 24):
        for y in (19, 20, 21):
            c.set(x, y, "W" if y < 21 else "L")
    for x in range(2, 9):  # cork filter with speckle
        for y in (19, 20, 21):
            c.set(x, y, "O" if (x + y) % 3 else "g")
    c.set(9, 19, "g"); c.set(9, 20, "g"); c.set(9, 21, "g")
    c.points([(24, 19), (24, 20), (24, 21), (25, 20)], "L")  # ash
    c.points([(25, 19), (25, 21), (26, 20)], "R")  # ember
    c.set(26, 19, "O")
    c.set(26, 21, "Y")
    c.outline("D")
    smoke = [(27, 16), (27, 15), (28, 14), (29, 13), (29, 12), (28, 11), (27, 10), (27, 9), (28, 8), (29, 7),
             (30, 6), (30, 5), (29, 4)]
    for i, (x, y) in enumerate(smoke):
        c.set(x, y, "L" if i % 3 else "W")
    return c.to_grid()


def pipe():
    c = Canvas(S)
    for x in range(1, 17):  # stem, black bit then wood shank
        for y in (20, 21):
            c.set(x, y, "D" if x < 6 else ("2" if y == 20 else "3"))
    c.set(16, 19, "2")
    for y in range(10, 25):  # bowl, rounded bottom
        w = 5 if y < 21 else 5 - (y - 20)
        for x in range(22 - w, 23 + w):
            c.set(x, y, "2")
    for y in range(11, 24):  # grain
        for x in range(17, 28):
            if c.get(x, y) == "2" and (x + (y // 3)) % 4 == 0:
                c.set(x, y, "3")
    _light_shade(c, 22, 16, 5, 7)
    for x in range(17, 28):  # rim and tobacco
        c.set(x, 10, "4")
    for x in range(18, 27):
        c.set(x, 11, "n")
    c.points([(20, 11), (23, 11)], "R")
    c.points([(21, 11)], "O")
    c.outline("4")
    for i, (x, y) in enumerate([(22, 8), (23, 7), (23, 6), (22, 5), (21, 4), (21, 3), (22, 2), (23, 1)]):
        c.set(x, y, "L" if i % 2 else "W")
    return c.to_grid()


def lollipop():
    c = Canvas(S)
    c.disc(18.5, 11.5, 9, "W")
    # two-colour spiral
    import math
    for y in range(32):
        for x in range(32):
            if c.get(x, y) != "W":
                continue
            dx, dy = x + 0.5 - 18.5, y + 0.5 - 11.5
            r = math.hypot(dx, dy)
            a = math.atan2(dy, dx)
            band = int((r * 0.9 + a * 1.6) // 1.4) % 3
            c.set(x, y, ("P", "R", "W")[band])
    c.outline("r")
    c.disc(14.5, 7.5, 1.4, "W")  # shine
    c.set(17, 5, "W")
    for i in range(13):  # paper stick angling into the mouth
        x, y = 12 - i // 2, 19 + i
        c.set(x, y, "W")
        c.set(x + 1, y, "L")
    return c.to_grid()


def bubblegum():
    c = Canvas(S)
    c.disc(16, 15, 11, "2")
    _light_shade(c, 16, 15, 11, 11)
    c.disc(11.5, 10.5, 3, "W", only_over="12")  # big soft highlight
    c.disc(12.5, 11.5, 1.6, "1")
    c.set(21, 9, "W")
    c.outline("4")
    return c.to_grid()


# -- catalogue -----------------------------------------------------------------------------------
# name -> (drawing, palette). Names are the Swift PixelSpriteKind raw values.

SPRITES = {
    "accessoryPartyHat": (party_hat(), {}),
    "accessoryCap": (cap(), ramp("red", accent="cream")),
    "accessoryCapBlack": (cap(), ramp("black", accent="gold")),
    "accessoryCapNavy": (cap(), ramp("navy", accent="cream")),
    "accessoryBeanie": (beanie(), ramp("blue", accent="cream")),
    "accessoryBeanieMustard": (beanie(), ramp("mustard", accent="charcoal")),
    "accessoryBeaniePink": (beanie(), ramp("pink", accent="cream")),
    "accessoryBucketHat": (bucket_hat(), ramp("tan")),
    "accessoryBucketHatOlive": (bucket_hat(), ramp("olive")),
    "accessoryFedora": (fedora(), ramp("charcoal", accent="red")),
    "accessoryRoundGlasses": (round_glasses(), {}),
    "accessoryShades": (shades(), ramp("black")),
    "accessoryAviators": (aviators(), {"2": (120, 214, 210, 255), "3": (70, 150, 170, 255), "4": (40, 90, 120, 255)}),
    "accessoryCatEye": (cat_eye(), ramp("tortoise")),
    "accessoryHeartGlasses": (heart_glasses(), {}),
    "accessoryMonocle": (monocle(), {}),
    "accessoryCigarette": (cigarette(), {}),
    "accessoryPipe": (pipe(), ramp("wood")),
    "accessoryLollipop": (lollipop(), {}),
    "accessoryBubblegum": (bubblegum(), ramp("pink")),
}
