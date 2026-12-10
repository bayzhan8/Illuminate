"""Animate a dual-simplex repair of the mill's broken plan."""

from fractions import Fraction as Q
import math

from matplotlib.patches import Polygon

from illuminate.draw import (HAIRLINE, PLAN, PRICE, SURFACE, TEXT, TEXT_DIM,
                             WARN, animate, chapter_dir, figure, style)
from linprog.lp import LP, vertices
from linprog.simplex import add_row, dual_simplex

if __package__:
    from .fig14a_pivot import draw_dictionary, equation_text, fraction_text, interpolate, live_text
else:
    from fig14a_pivot import draw_dictionary, equation_text, fraction_text, interpolate, live_text

OUT = chapter_dir("16-dual-simplex")
VARIABLES = ("t", "f", "s₁", "s₂", "s₃")
BASE_A = (
    (Q(1), Q(2), Q(1), Q(0)),
    (Q(1), Q(1), Q(0), Q(1)),
)
BASE_B = (Q(32), Q(20))
BASE_C = (Q(3), Q(5), Q(0), Q(0))
START_BASIS = (0, 1)
GLUE_ROW = (Q(2), Q(3), Q(0), Q(0))
GLUE_STOCK = Q(50)
A, B, C, BASIS = add_row(
    BASE_A, BASE_B, BASE_C, START_BASIS, GLUE_ROW, GLUE_STOCK
)
RESULT = dual_simplex(A, B, C, BASIS, max_pivots=10)


START = RESULT.steps[0].x[:2]
FINAL = RESULT.x[:2]
START_GLUE = sum((a * x for a, x in zip(GLUE_ROW[:2], START)), Q(0))
FINAL_GLUE = sum((a * x for a, x in zip(GLUE_ROW[:2], FINAL)), Q(0))
START_VALUE = sum((a * x for a, x in zip(BASE_C[:2], START)), Q(0))
FINAL_VALUE = RESULT.value
START_EXCESS = START_GLUE - GLUE_STOCK
RATIO_VALUES = tuple(
    RESULT.steps[0].pivot.ratios[index] for index in (2, 3)
)
PRICE_VECTOR = RESULT.steps[-1].dictionary.y
BILL_TERMS = (
    BASE_B[0] * PRICE_VECTOR[0],
    BASE_B[1] * PRICE_VECTOR[1],
    GLUE_STOCK * PRICE_VECTOR[2],
)
PRICE_BILL_TEXT = (
    f"prices y = ({', '.join(fraction_text(value) for value in PRICE_VECTOR)})"
    f"    bill {' + '.join(fraction_text(value) for value in BILL_TERMS if value)}"
    f" = {fraction_text(sum(BILL_TERMS, Q(0)))}"
)
TITLE = "Keep the prices fair; repair the plan"
SUBTITLES = (
    "the new glue row breaks the old optimum by 2 tonnes",
    "idle press costs 1 per tonne freed, so s₂ enters and s₃ leaves",
    "the plan slides up the lathe wall toward the glue limit",
    "at (4, 14) the plan is feasible and the prices are (1, 0, 1)",
)
START_HOLD = 18
PRICE_MOVE = 18
RATIO_HOLD = PRICE_MOVE + 16
MOVE_FRAMES = 30
FINAL_HOLD = 24
TOTAL_FRAMES = START_HOLD + RATIO_HOLD + MOVE_FRAMES + FINAL_HOLD
HOLD_INDICES = (
    START_HOLD - 1,
    START_HOLD + RATIO_HOLD - 1,
    START_HOLD + RATIO_HOLD + MOVE_FRAMES - 1,
    TOTAL_FRAMES - 1,
)
LATHE_ROW = (Q(1), Q(2))
PRESS_ROW = (Q(1), Q(1))
GLUE_WALL_ANCHOR = (Q(12), Q(26, 3))
LATHE_WALL_ANCHOR = (Q(2), Q(15))
PRESS_WALL_ANCHOR = (Q(15), Q(5))
START_LABEL_ANCHOR = START
FINAL_LABEL_ANCHOR = FINAL
RATIO_ROW_ANCHORS = ((Q(1, 2), Q(1)), (Q(1, 2), Q(0)))
RATIO_LABEL_ANCHORS = ((Q(9, 20), Q(1)), (Q(1, 4), Q(0)))


def basis_text(iteration):
    return f"basis: {', '.join(VARIABLES[i] for i in iteration.basis)}"


def dictionary_text(iteration):
    return equation_text(iteration, VARIABLES)


def frame_state(index):
    index = max(0, min(index, TOTAL_FRAMES - 1))
    if index < START_HOLD:
        return 0, Q(0)
    index -= START_HOLD
    if index < RATIO_HOLD:
        return 1, Q(0)
    index -= RATIO_HOLD
    if index < MOVE_FRAMES:
        progress = Q(index, max(1, MOVE_FRAMES - 1))
        return 2, progress * progress * (3 - 2 * progress)
    return 3, Q(1)


def point_at(progress):
    return interpolate(START, FINAL, Q(progress))


def subtitle_for_frame(index):
    return SUBTITLES[frame_state(index)[0]]


def _region():
    rows = (
        LATHE_ROW, PRESS_ROW, (Q(-1), Q(0)), (Q(0), Q(-1)),
        (Q(2), Q(3)),
    )
    bounds = (Q(32), Q(20), Q(0), Q(0), GLUE_STOCK)
    points = vertices(LP.build(c=(0, 0), A=rows, b=bounds))
    center = (
        sum((point[0] for point in points), Q(0)) / len(points),
        sum((point[1] for point in points), Q(0)) / len(points),
    )
    return tuple(sorted(
        points,
        key=lambda point: math.atan2(
            float(point[1] - center[1]), float(point[0] - center[0])
        ),
    ))


REGION = _region()
START_DICTIONARY = RESULT.steps[0]
FINAL_DICTIONARY = RESULT.steps[-1]


def repair_frame(index):
    stage, progress = frame_state(index)
    price_progress = Q(max(0, min(PRICE_MOVE, index - START_HOLD)), PRICE_MOVE)
    price_progress = price_progress * price_progress * (3 - 2 * price_progress)
    current = interpolate(START_DICTIONARY.x, FINAL_DICTIONARY.x, progress)
    prices = interpolate(START_DICTIONARY.dictionary.y, PRICE_VECTOR, price_progress)
    return stage, current, prices


def draw_repair_geometry(ax, point, feasible):
    style(ax, xlabel="3-ply batches t", ylabel="5-ply batches f")
    ax.set(xlim=(-0.8, 21), ylim=(-0.8, 19), xticks=range(0, 21, 4),
           yticks=range(0, 19, 4))
    ax.set_aspect("equal", adjustable="box")
    ax.add_patch(Polygon(REGION, closed=True, facecolor=PLAN, alpha=0.12,
                         edgecolor=PLAN, linewidth=1.0, zorder=1))
    for row, stock, label, anchor, offset, color in (
        (LATHE_ROW, BASE_B[0], "lathe", LATHE_WALL_ANCHOR, (-17, 11), TEXT_DIM),
        (PRESS_ROW, BASE_B[1], "press", PRESS_WALL_ANCHOR, (11, -17), TEXT_DIM),
        (GLUE_ROW[:2], GLUE_STOCK, "glue limit", GLUE_WALL_ANCHOR, (18, 8), WARN),
    ):
        xs = (Q(0), Q(21))
        ys = tuple((stock - row[0] * t) / row[1] for t in xs)
        ax.plot(xs, ys, color=color, lw=1.7 if color == WARN else 1, zorder=3)
        ax.annotate(label, anchor, xytext=offset, textcoords="offset points",
                    color=color, fontsize=9, zorder=8,
                    bbox=dict(facecolor=SURFACE, edgecolor="none", pad=1),
                    arrowprops=dict(arrowstyle="-", color=color, lw=0.6))
    ax.plot(*zip(point, FINAL), color=PLAN, lw=1.2, ls="--", zorder=4)
    ax.plot(*zip(START, point), color=PLAN, lw=2.4, zorder=5)
    ax.plot(*FINAL, "o", mfc=SURFACE, mec=WARN, mew=1.2, ms=7, zorder=6)
    ax.plot(*START, "o", mfc=SURFACE, mec=PLAN, mew=1.0, ms=6, zorder=6)
    ax.plot(*point, "o", color=PLAN, mec=SURFACE, mew=1.4, ms=8, zorder=7)
    ax.annotate("glue fits" if feasible else "over glue stock", point,
                xytext=(-15, -22), textcoords="offset points", ha="right",
                color=PLAN if feasible else WARN, fontsize=9, zorder=9,
                bbox=dict(facecolor=SURFACE, edgecolor="none", pad=1),
                arrowprops=dict(arrowstyle="-", color=PLAN if feasible else WARN, lw=0.6))


def draw_dual_ratio(ax, stage):
    ax.axis("off")
    if stage == 3:
        ax.text(0, 0.65, "Feasible plan = fair bill → optimal", transform=ax.transAxes,
                color=PLAN, fontsize=11, weight="semibold")
        return
    ax.text(0, 0.98, "Dual ratio · cost per tonne of glue freed",
            color=TEXT, va="top", fontsize=10, transform=ax.transAxes)
    for i, (label, value) in enumerate(zip(("idle lathe (s₁)", "idle press (s₂)"), RATIO_VALUES)):
        y = 0.61 - 0.31 * i
        color = PLAN if i == 1 and stage else TEXT_DIM
        ax.text(0, y, label, transform=ax.transAxes, fontsize=9, color=color, va="center")
        ax.plot([0.43, 0.43 + 0.30 * float(value / max(RATIO_VALUES))], [y, y],
                transform=ax.transAxes, color=color, lw=5, solid_capstyle="butt")
        ax.text(0.77, y, f"{value}" + (" · enters" if i == 1 and stage else ""),
                transform=ax.transAxes, va="center", fontsize=9.5, color=color)


def repair_gif():
    fig, ax = figure(12.0, 6.2)
    ax.set_position((0.08, 0.19, 0.37, 0.61))
    panel = fig.add_axes((0.51, 0.39, 0.44, 0.42))
    ratio = fig.add_axes((0.51, 0.19, 0.44, 0.17))
    fig.text(0.08, 0.95, TITLE, fontsize=14, color=TEXT, weight="semibold")
    subtitle = fig.text(0.08, 0.89, "", fontsize=10, color=TEXT_DIM)
    plan = fig.text(0.08, 0.083, "", fontsize=10, color=PLAN)
    status = fig.text(0.08, 0.042, "", fontsize=10)
    price = fig.text(0.51, 0.083, "", fontsize=10, color=PRICE)
    bill = fig.text(0.51, 0.042, "", fontsize=10, color=PRICE)

    def update(index):
        stage, current, prices = repair_frame(index)
        point = current[:2]
        value = sum(a * x for a, x in zip(C, current))
        cap = sum(a * y for a, y in zip(B, prices))
        glue_slack = current[4]
        feasible = glue_slack >= 0
        iteration = FINAL_DICTIONARY if stage == 3 else START_DICTIONARY
        pivot = iteration.pivot
        subtitle.set_text(SUBTITLES[stage])
        for axes in (ax, panel, ratio):
            axes.clear()
        draw_repair_geometry(ax, point, feasible)
        draw_dictionary(panel, iteration, VARIABLES, current, value,
                        entering=pivot.entering if stage else None, leaving=pivot.leaving)
        draw_dual_ratio(ratio, stage)
        plan.set_text(f"plan ({', '.join(map(live_text, point))})  ·  z = {live_text(value)}")
        status.set_text(
            f"glue: {live_text(GLUE_STOCK - glue_slack)} of {GLUE_STOCK} t  ·  "
            + ("feasible" if feasible else f"{live_text(-glue_slack)} t over")
        )
        status.set_color(PLAN if feasible else WARN)
        price.set_text(f"fair prices y = ({', '.join(map(live_text, prices))})")
        bill.set_text(f"fair bill = {live_text(cap)}"
                      + (" · matches feasible plan" if feasible else " · ceiling for feasible plans"))
        return []

    animate(fig, update, TOTAL_FRAMES, OUT / "repair.gif", fps=12, hold=3.0,
            preserve_colors=(PLAN, PRICE, WARN))


if __name__ == "__main__":
    repair_gif()
