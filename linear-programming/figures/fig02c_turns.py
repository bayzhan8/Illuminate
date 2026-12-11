"""Chapter 2: when the value line lies along a wall, the whole edge ties."""

from matplotlib.lines import Line2D

from illuminate.draw import HAIRLINE, PLAN, TEXT, TEXT_DIM, chapter_dir, figure, save
from linprog import mill as f
from linprog.lp import LP, vertices
if __package__:
    from .scene import arrow, draw_axes, draw_region, iso_value, mark, roubles, unit
else:
    from scene import arrow, draw_axes, draw_region, iso_value, mark, roubles, unit

OUT = chapter_dir("02-best-is-a-corner")
GALLERY = [(1, 3), (3, 5), (1, 1), (3, 1)]
NAMES = {(0, 16): "all 5-ply", (8, 12): "8 3-ply, 12 5-ply",
         (20, 0): "all 3-ply", (0, 0): "nothing made"}


def best_of(c):
    lp = LP.build(c=c, A=[list(r) for r in f.MILL.A], b=list(f.MILL.b))
    pts = vertices(lp)
    top = max(lp.value(p) for p in pts)
    return lp, [p for p in pts if lp.value(p) == top], top


def turns_png():
    fig, ax = figure(10.5, 5.8)
    ax.set_position((0.085, 0.16, 0.53, 0.63))
    fig.text(0.07, 0.94, "When the value line lies on a wall, the whole edge ties",
             fontsize=14, weight="semibold", color=TEXT)
    fig.text(0.07, 0.87, "At c = (1, 1), the highest value line is the press wall.",
             fontsize=10, color=TEXT_DIM)

    c = GALLERY[2]
    lp, best, top = best_of(c)
    draw_axes(ax)
    ax.set(xlim=(-1, 23), ylim=(-1, 18.5))
    draw_region(ax, lp)
    iso_value(ax, float(top), c=c, linewidth=1.0, color=TEXT_DIM)
    ax.plot(*zip(*best), color=PLAN, lw=5, solid_capstyle="round", zorder=6)
    for point in best:
        mark(ax, point, size=8)
    mid = tuple(sum(axis) / len(best) for axis in zip(*best))
    dx, dy = (5 * component for component in unit(c))
    arrow(ax, (float(mid[0]) - dx, float(mid[1]) - dy), (dx, dy), TEXT)
    ax.annotate("c = (1, 1)", (float(mid[0]) - dx, float(mid[1]) - dy),
                xytext=(-7, -8), textcoords="offset points", ha="right", va="top",
                fontsize=9, color=TEXT)

    fig.text(0.65, 0.75, "Every blue point on the edge", color=PLAN,
             fontsize=11, weight="semibold")
    endpoints = " to ".join(str(tuple(map(int, point))) for point in sorted(best))
    fig.text(0.65, 0.67, f"{endpoints}\nSame value: {roubles(top)}",
             color=PLAN, fontsize=10, linespacing=1.5)
    fig.add_artist(Line2D((0.65, 0.93), (0.60, 0.60),
                          transform=fig.transFigure, color=HAIRLINE, lw=0.7))
    fig.text(0.65, 0.54, "Turn c and the winner changes:", color=TEXT, fontsize=10)
    for i, direction in enumerate(direction for direction in GALLERY if direction != c):
        _, winners, value = best_of(direction)
        fig.text(0.65, 0.46 - i * 0.10,
                 f"c = {direction}: {NAMES[winners[0]]}\n{roubles(value)}",
                 color=TEXT_DIM, fontsize=9, linespacing=1.4)
    save(fig, OUT / "turns.png", tight=False)


if __name__ == "__main__":
    turns_png()
