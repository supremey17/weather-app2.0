"""A tiny 16x16 drawing surface for building sprites from shapes instead of typing every pixel.

Draw fills with rect/disc, then call outline() to wrap everything in a 1px border, the same way
a pixel artist would. to_grid() returns the familiar list of 16 strings.
"""

from __future__ import annotations

SIZE = 16


class Canvas:
    def __init__(self, size: int = SIZE):
        self.size = size
        self.px = [["." for _ in range(size)] for _ in range(size)]

    # -- primitives -------------------------------------------------------------------------
    def inside(self, x: int, y: int) -> bool:
        return 0 <= x < self.size and 0 <= y < self.size

    def set(self, x: int, y: int, c: str):
        if self.inside(x, y):
            self.px[y][x] = c

    def get(self, x: int, y: int) -> str:
        return self.px[y][x] if self.inside(x, y) else "."

    def rect(self, x: int, y: int, w: int, h: int, c: str):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def disc(self, cx: float, cy: float, r: float, c: str, only_over: str | None = None):
        """Filled circle. Centres on .5 give even-width discs."""
        for y in range(self.size):
            for x in range(self.size):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + 0.25:
                    if only_over is None or self.px[y][x] in only_over:
                        self.set(x, y, c)

    def erase_disc(self, cx: float, cy: float, r: float):
        self.disc(cx, cy, r, ".")

    def points(self, pts, c: str):
        for x, y in pts:
            self.set(x, y, c)

    def replace(self, old: str, new: str, where=lambda x, y: True):
        for y in range(self.size):
            for x in range(self.size):
                if self.px[y][x] in old and where(x, y):
                    self.px[y][x] = new

    # -- effects ----------------------------------------------------------------------------
    def outline(self, c: str = "K", diagonal: bool = False):
        """Puts `c` on every clear pixel that touches a filled one."""
        filled = {(x, y) for y in range(self.size) for x in range(self.size) if self.px[y][x] != "."}
        nbrs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        if diagonal:
            nbrs += [(1, 1), (1, -1), (-1, 1), (-1, -1)]
        for x, y in list(filled):
            for dx, dy in nbrs:
                if self.inside(x + dx, y + dy) and (x + dx, y + dy) not in filled:
                    self.px[y + dy][x + dx] = c

    def shade_bottom(self, fill: str, shade: str, depth: int = 1):
        """Darkens the bottom `depth` pixels of every column of `fill` (light from above)."""
        for x in range(self.size):
            ys = [y for y in range(self.size) if self.px[y][x] == fill]
            if not ys:
                continue
            bottom = max(ys)
            for y in range(bottom - depth + 1, bottom + 1):
                if self.px[y][x] == fill:
                    self.px[y][x] = shade

    def highlight_top_left(self, fill: str, light: str):
        """Lightens fill pixels whose top or left neighbour is not fill."""
        hits = []
        for y in range(self.size):
            for x in range(self.size):
                if self.px[y][x] == fill and (self.get(x, y - 1) not in fill or self.get(x - 1, y) not in fill):
                    hits.append((x, y))
        for x, y in hits:
            self.px[y][x] = light

    def paste(self, other: "Canvas", dx: int = 0, dy: int = 0):
        for y in range(other.size):
            for x in range(other.size):
                if other.px[y][x] != ".":
                    self.set(x + dx, y + dy, other.px[y][x])

    def to_grid(self) -> list[str]:
        return ["".join(row) for row in self.px]
