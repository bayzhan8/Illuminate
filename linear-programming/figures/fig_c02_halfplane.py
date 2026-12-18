"""Chapter 2: one limit, t + 2f <= 32, draws a line and keeps one side.

A still. Three plans in one column, 6 batches of 3-ply each, below, on and
above the line, each labelled with the lathe hours it needs.
"""

from illuminate.draw import PLAN, PRICE, TEXT, chapter_dir, figure, save, tag
from linprog import mill as f
from scene import WINDOW_POLY, clip, draw_axes, draw_wall, fill, heading, mark

OUT = chapter_dir("02-a-limit-is-an-inequality")
LATHE, HOURS = f.MILL.A[0], f.MILL.b[0]
TESTS = [(6, 8), (6, 13), (6, 14)]


def hours(p):
    return LATHE[0] * p[0] + LATHE[1] * p[1]


def halfplane_png():
    fig, ax = figure(7.6, 5.2)
    draw_axes(ax)
    heading(ax, "one limit draws a line and keeps one side of it")
    a, b = tuple(float(v) for v in LATHE), float(HOURS)
    fill(ax, clip(WINDOW_POLY, a, b, keep_le=True), PLAN, 0.13)
    draw_wall(ax, 0, "t + 2f = 32", at=20.0)
    tag(ax, 8.5, 2.2, "t + 2f < 32: lathe time to spare", color=PLAN, size=9.5)
    tag(ax, 9.0, 16.6, "t + 2f > 32: not enough lathe time", color=PRICE, size=9.5)
    for p in TESTS:
        used = hours(p)
        word = "allowed" if used < HOURS else ("exactly 32" if used == HOURS else "too many")
        mark(ax, p, f"({p[0]}, {p[1]}): {used} hours, {word}",
             color=PLAN if used <= HOURS else PRICE, dx=0.6, dy=0.0)
    save(fig, OUT / "halfplane.png")


if __name__ == "__main__":
    halfplane_png()
