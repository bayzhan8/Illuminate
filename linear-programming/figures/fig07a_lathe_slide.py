"""The best corner follows the lathe wall, then stops at the press wall."""

from fractions import Fraction

from illuminate.draw import (HAIRLINE, PLAN, PRICE, SURFACE, TEXT, TEXT_DIM,
                             animate, chapter_dir, figure)
from linprog import mill as f
from linprog.lp import best_by_enumeration

if __package__:
    from .fig07b_value_curves import (draw_value_curve, fair_offer_corners,
                                     offer_line_table, slope, stock_lp, value_knots)
    from .scene import Stages, draw_axes, draw_region, line_where
else:
    from fig07b_value_curves import (draw_value_curve, fair_offer_corners,
                                    offer_line_table, slope, stock_lp, value_knots)
    from scene import Stages, draw_axes, draw_region, line_where

OUT = chapter_dir("07-one-more")
START = Fraction(16)
END = Fraction(44)
FIRST_BEND = f.MILL.b[1]
SECOND_BEND = f.MILL.b[0]
THIRD_BEND = 2 * f.MILL.b[1]
CURVE_END = Fraction(48)
SPECS = ((0, 12), (16, 12), (24, 20), (20, 25), (16, 1))
RANGES = (
    (START, START),
    (START, FIRST_BEND),
    (FIRST_BEND, SECOND_BEND),
    (SECOND_BEND, THIRD_BEND),
    (THIRD_BEND, END),
)
STAGES = Stages(*SPECS)
LATHE_LABEL_T = Fraction(6)
PRESS_LABEL_T = Fraction(16)
SUBTITLES = (
    "The lathe starts short. The press wall stays fixed.",
    "Until the press is full, each extra lathe hour makes one more 3-ply batch.",
    "The two walls meet at the best plan. Watch it climb the press wall.",
    "The best plan shifts toward 5-ply until the press is the only limit.",
    "The lathe wall keeps moving, but the best plan and the value stay put.",
)


def exact_stage(i):
    stage, _ = STAGES(i)
    start = sum(move + pause for move, pause in SPECS[:stage])
    move, pause = SPECS[stage]
    offset = i - start
    if move == 0 or offset >= move:
        return stage, Fraction(1)
    progress = Fraction(offset, move)
    return stage, progress * progress * (3 - 2 * progress)


def lathe_lp(stock):
    return stock_lp(0, stock)


def wall_label_anchors(stock):
    stock = Fraction(stock)
    lathe_row, press_row = f.MILL.A
    lathe_anchor = (
        LATHE_LABEL_T,
        (stock - lathe_row[0] * LATHE_LABEL_T) / lathe_row[1],
    )
    press_anchor = (
        PRESS_LABEL_T,
        (f.MILL.b[1] - press_row[0] * PRESS_LABEL_T) / press_row[1],
    )
    return lathe_anchor, press_anchor


def display(value):
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    return f"{float(value):.1f}".rstrip("0").rstrip(".")


def draw_tracker(ax, knots, stock, value, active):
    ax.set(xlim=(14, float(CURVE_END)), ylim=(40, 108),
           xticks=(16, 20, 32, 40, 48), yticks=(40, 60, 80, 100),
           xlabel="lathe hours b", ylabel="thousand roubles")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(color=HAIRLINE, linewidth=0.7, linestyle=":")
    draw_value_curve(ax, knots)
    ax.plot(*zip(*active), color=PRICE, ls=(0, (3, 3)), lw=1.7, zorder=5)
    ax.vlines(float(stock), 40, float(value), color=PLAN, lw=1.3, linestyle=":")
    ax.plot(float(stock), float(value), "o", color=PLAN, markersize=8,
            markeredgecolor=SURFACE, markeredgewidth=1.5, zorder=8)
    ax.set_title(f"best value · {display(value)}", color=PLAN, fontsize=11, pad=12)


def lathe_slide():
    fig, ax = figure(11.6, 6.1)
    ax.set_position([0.09, 0.23, 0.38, 0.55])
    curve = fig.add_axes([0.57, 0.23, 0.35, 0.55])
    fig.text(0.09, 0.95, "One moving wall, one moving corner, one changing price",
             color=TEXT, fontsize=14, weight="semibold")
    subtitle = fig.text(0.09, 0.895, "", color=TEXT_DIM, fontsize=10.5)
    note = fig.text(0.09, 0.09, "", color=PLAN, fontsize=10.5)
    price = fig.text(0.57, 0.09, "", color=PRICE, fontsize=10.5)
    frames = STAGES.total
    lines = offer_line_table(0, CURVE_END, fair_offer_corners())
    knots = value_knots(0, START, CURVE_END, lines)
    segments = tuple(zip(knots, knots[1:]))
    path = [
        best_by_enumeration(lathe_lp(b))[0]
        for b in range(int(START), int(THIRD_BEND) + 1)
    ]

    def update(i):
        i = min(i, frames - 1)
        stage, progress = exact_stage(i)
        if i == frames - 1:
            progress = Fraction(1)
        b = RANGES[stage][0] + (RANGES[stage][1] - RANGES[stage][0]) * progress
        lp = lathe_lp(b)
        point, value = best_by_enumeration(lp)
        active = next(segment for segment in segments if b < segment[1][0])
        worth = slope(*active)

        ax.clear()
        draw_axes(ax)
        ax.set(xlim=(-0.5, 23), ylim=(-0.5, 22.5))
        ax.set_yticks(range(0, 23, 4))
        draw_region(ax, lp)
        line_where(ax, f.MILL.A[0], float(b), color=PRICE, linewidth=1.6, zorder=4)
        line_where(ax, f.MILL.A[1], f.MILL.b[1],
                   color=TEXT, linewidth=1.35, zorder=4)
        trail_stock = min(b, THIRD_BEND)
        trail = path[:int(trail_stock - START) + 1]
        if trail_stock.denominator != 1:
            trail.append(point)
        ax.plot([float(vertex[0]) for vertex in trail],
                [float(vertex[1]) for vertex in trail],
                color=PLAN, linewidth=1.2, zorder=5,
                solid_capstyle="round")
        for stock in (FIRST_BEND, SECOND_BEND, THIRD_BEND):
            if b < stock:
                continue
            knot = path[int(stock - START)]
            ax.plot([float(knot[0])], [float(knot[1])], "o", color=PLAN,
                    markeredgecolor=SURFACE, markeredgewidth=1.2,
                    markersize=5, zorder=7)
        ax.plot([float(point[0])], [float(point[1])], "o", color=PLAN,
                markeredgecolor=SURFACE, markeredgewidth=1.8,
                markersize=9, zorder=8)

        lathe_anchor, press_anchor = wall_label_anchors(b)
        for label, anchor, offset, ha, va, color in (
            ("lathe wall", lathe_anchor, (-8, -8), "right", "top", PRICE),
            ("press wall", press_anchor, (8, 8), "left", "bottom", TEXT_DIM),
        ):
            ax.annotate(
                label,
                xy=tuple(float(value) for value in anchor),
                xytext=offset,
                textcoords="offset points",
                color=color,
                fontsize=8.6,
                ha=ha,
                va=va,
                bbox=dict(boxstyle="square,pad=0.18", facecolor=SURFACE,
                          edgecolor=TEXT_DIM, linewidth=0.45),
                arrowprops=dict(arrowstyle="-", color=TEXT_DIM,
                                linewidth=0.55, shrinkA=2, shrinkB=1),
                zorder=9,
            )

        curve.clear()
        draw_tracker(curve, knots, b, value, active)
        subtitle.set_text(
            f"At {b} hours, the curve goes flat. Extra lathe hours add nothing."
            if b == THIRD_BEND else SUBTITLES[stage]
        )
        ax.set_title("best plan in the mill", color=PLAN, fontsize=11, pad=12)
        note.set_text(
            f"b = {display(b)} h   ·   plan ({display(point[0])}, {display(point[1])})"
        )
        price.set_text(f"next slope: +{display(worth)} thousand roubles/hour" if worth
                       else "next slope: 0 · extra lathe time is idle")
        return []

    animate(fig, update, frames, OUT / "lathe_slide.gif", fps=12, hold=3.0,
            preserve_colors=(PLAN, PRICE))


if __name__ == "__main__":
    lathe_slide()
