"""Chapter 1: a plan is a point, and the same two numbers are an arrow.

A still. Four plans as dots; one of them also drawn as an arrow from the
origin with its two numbers read off the axes, and half of it on the arrow.
"""

from illuminate.draw import PLAN, TEXT_DIM, chapter_dir, figure, save
from scene import arrow, draw_axes, heading, mark

OUT = chapter_dir("01-a-plan-is-a-point")
NOTHING, ALL_FIVE, SOME, BEST = (0, 0), (0, 16), (6, 8), (8, 12)
HALF = (BEST[0] / 2, BEST[1] / 2)


def points_png():
    fig, ax = figure(7.6, 5.2)
    draw_axes(ax)
    heading(ax, "every plan is a point, and an arrow from the origin")
    ax.plot([BEST[0], BEST[0]], [0, BEST[1]], color=TEXT_DIM, lw=0.9, ls=(0, (3, 3)), zorder=2)
    ax.plot([0, BEST[0]], [BEST[1], BEST[1]], color=TEXT_DIM, lw=0.9, ls=(0, (3, 3)), zorder=2)
    arrow(ax, (0, 0), BEST, PLAN)
    mark(ax, NOTHING, "(0, 0): make nothing", dx=0.9, dy=1.3)
    mark(ax, ALL_FIVE, "(0, 16): only 5-ply", dx=0.6, dy=0.0)
    mark(ax, SOME, "(6, 8)", dx=0.6, dy=-0.6)
    mark(ax, BEST, "(8, 12): 8 of 3-ply, 12 of 5-ply", dx=0.6, dy=0.3)
    mark(ax, HALF, "half of it: (4, 6)", size=7, dx=0.6, dy=-0.5)
    save(fig, OUT / "points.png")


if __name__ == "__main__":
    points_png()
