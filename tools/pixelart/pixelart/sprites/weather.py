"""Weather condition sprites, built from shapes so they share one cloud, one sun and one light
direction (top-left). Full colour, no tint layer: these read the same on every backdrop.
"""

from ..canvas import Canvas


def _cloud(fill="W", shade="s", light=None, outline="k", dx=0, dy=0, base_row=11, small=False) -> Canvas:
    c = Canvas()
    if small:
        c.disc(4.5 + dx, 9.5 + dy, 1.8, fill)
        c.disc(7.5 + dx, 7.5 + dy, 2.6, fill)
        c.disc(10.5 + dx, 9 + dy, 2.0, fill)
        c.rect(3 + dx, 9 + dy, 9, base_row - 8, fill)
    else:
        c.disc(4 + dx, 9.5 + dy, 1.9, fill)
        c.disc(7.5 + dx, 6.5 + dy, 3.0, fill)
        c.disc(11.5 + dx, 8 + dy, 2.6, fill)
        c.rect(2 + dx, 9 + dy, 12, base_row - 8, fill)
    # flatten the bottom
    c.rect(0, base_row + dy + 1, 16, 16, ".")
    c.shade_bottom(fill, shade, depth=2)
    if light:
        c.highlight_top_left(fill, light)
    c.outline(outline)
    return c


def _sun(cx=7.5, cy=7.5, r=3.6, rays=True) -> Canvas:
    c = Canvas()
    c.disc(cx, cy, r, "Y")
    # rim shading bottom-right, highlight top-left
    for y in range(16):
        for x in range(16):
            if c.get(x, y) == "Y" and (x - cx) + (y - cy) > r * 0.9:
                c.set(x, y, "O")
    c.disc(cx - 1.2, cy - 1.2, 1.1, "w", only_over="Y")
    c.outline("o")
    if rays:
        ix, iy = int(cx), int(cy)
        reach = int(r) + 3
        for d in (reach, reach + 1):
            c.points([(ix, iy - d), (ix + 1, iy - d), (ix, iy + 1 + d), (ix + 1, iy + 1 + d),
                      (ix - d, iy), (ix - d, iy + 1), (ix + 1 + d, iy), (ix + 1 + d, iy + 1)], "Y")
        diag = reach - 1
        c.points([(ix - diag, iy - diag), (ix + 1 + diag, iy - diag),
                  (ix - diag, iy + 1 + diag), (ix + 1 + diag, iy + 1 + diag)], "O")
    return c


def _moon(cx=8, cy=7.5, r=5.2, bite=(10.5, 5.5, 4.2)) -> Canvas:
    c = Canvas()
    c.disc(cx, cy, r, "m")
    c.erase_disc(*bite)
    c.disc(cx - 2.2, cy + 2.2, 0.8, "e", only_over="m")
    c.disc(cx - 3.2, cy - 0.5, 0.6, "e", only_over="m")
    c.shade_bottom("m", "e", depth=1)
    c.outline("k")
    return c


def sun():
    return _sun().to_grid()


def moon():
    c = _moon()
    c.points([(13, 10), (12, 2), (14, 13)], "W")
    c.points([(13, 9), (13, 11), (12, 10), (14, 10)], "c")
    return c.to_grid()


def cloud():
    return _cloud(light=None, dy=1).to_grid()


def cloud_sun():
    c = _sun(cx=10, cy=5.5, r=2.8, rays=False)
    c.points([(10, 1), (14, 5), (13, 2), (7, 2), (14, 9)], "Y")
    c.paste(_cloud(dx=-1, dy=3, small=True))
    return c.to_grid()


def cloud_moon():
    m = _moon(cx=10, cy=5.5, r=3.6, bite=(12, 4, 2.8))
    m.points([(4, 2), (13, 10), (6, 0)], "W")
    m.paste(_cloud(dx=-1, dy=3, small=True))
    return m.to_grid()


def _rain_cloud(fill="L", shade="t"):
    return _cloud(fill=fill, shade=shade, dy=-2, base_row=10)


def rain():
    c = _rain_cloud()
    for x, y in [(4, 12), (8, 11), (12, 12), (6, 14), (10, 14)]:
        c.set(x, y, "c")
        c.set(x, y + 1, "B")
    return c.to_grid()


def snow():
    c = _cloud(fill="W", shade="s", dy=-2, base_row=10)
    for x, y in [(4, 12), (11, 12), (7, 14)]:
        c.points([(x, y), (x - 1, y + 1), (x + 1, y + 1), (x, y + 2)], "W")
        c.set(x, y + 1, "c")
    return c.to_grid()


def storm():
    c = _cloud(fill="t", shade="u", dy=-2, base_row=10, outline="D")
    bolt = [(9, 10), (8, 11), (7, 12), (8, 12), (9, 12), (8, 13), (7, 14), (6, 15)]
    c.points(bolt, "Y")
    c.points([(10, 10), (10, 11), (9, 11), (10, 12), (9, 13), (8, 14), (7, 15)], "O")
    c.points([(3, 12), (12, 12), (4, 14), (12, 14)], "c")
    return c.to_grid()


def fog():
    c = _cloud(fill="L", shade="t", dy=-3, base_row=9)
    for y, spans in [(11, [(1, 5), (7, 13)]), (13, [(3, 8), (10, 14)]), (15, [(0, 4), (6, 11)])]:
        for a, b in spans:
            for x in range(a, b + 1):
                c.set(x, y, "f")
            c.set(a, y, "L")
            c.set(b, y, "L")
    return c.to_grid()


SPRITES = {
    "sun": sun(),
    "moon": moon(),
    "cloud": cloud(),
    "cloudSun": cloud_sun(),
    "cloudMoon": cloud_moon(),
    "rain": rain(),
    "snow": snow(),
    "storm": storm(),
    "fog": fog(),
}
