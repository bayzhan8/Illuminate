"""Animate the mill's two exact simplex pivots."""

from fractions import Fraction as Q
import math

from matplotlib.patches import Polygon

from illuminate.draw import (HAIRLINE, PLAN, PRICE, SURFACE, TEXT, TEXT_DIM,
                             WARN, animate, chapter_dir, figure, style)
from linprog.lp import LP, vertices
from linprog.simplex import simplex

OUT = chapter_dir("14-simplex")
VARIABLES = ("t", "f", "s₁", "s₂")
MILL_A = ((Q(1), Q(2), Q(1), Q(0)),
          (Q(1), Q(1), Q(0), Q(1)))
MILL_B = (Q(32), Q(20))
MILL_C = (Q(3), Q(5), Q(0), Q(0))
START_BASIS = (2, 3)
WALK = simplex(MILL_A, MILL_B, MILL_C, START_BASIS)
POINTS = tuple(step.x[:2] for step in WALK.steps)
START, MIDDLE, FINAL = POINTS
FIRST_PIVOT, SECOND_PIVOT = (
    WALK.steps[0].pivot, WALK.steps[1].pivot
)
TITLE = "Each pivot trades one tight row for another"
SUBTITLES = (
    "start at (0, 0): f has the largest reduced cost, +5",
    "f enters; the ratio test stops at the lathe wall",
    "at (0, 16), t earns +1/2 along the lathe wall",
    "t enters; the press runs out first",
    "at (8, 12), both reduced costs are non-positive",
)
HOLD_FRAMES = 22
MOVE_FRAMES = 28
TOTAL_FRAMES = 3 * HOLD_FRAMES + 2 * MOVE_FRAMES
HOLD_INDICES = (
    HOLD_FRAMES - 1,
    HOLD_FRAMES + MOVE_FRAMES + HOLD_FRAMES - 1,
    TOTAL_FRAMES - 1,
)
CORNER_LABEL_ANCHORS = POINTS
F_EDGE_LABEL_ANCHOR = (Q(0), Q(8))
T_EDGE_LABEL_ANCHOR = (Q(4), Q(14))


def fraction_text(value):
    value = Q(value)
    sign = "−" if value < 0 else ""
    numerator = abs(value.numerator)
    if value.denominator == 1:
        return f"{sign}{numerator}"
    return f"{sign}{numerator}/{value.denominator}"


def coefficient_text(variable, value):
    value = Q(value)
    if value == 1:
        return variable
    if value.denominator == 1:
        return f"{value.numerator}{variable}"
    if value.numerator == 1:
        return f"{variable}/{value.denominator}"
    return f"({value.numerator}/{value.denominator}){variable}"


def _ease(index, count):
    p = Q(index, max(1, count - 1))
    return p * p * (3 - 2 * p)


def frame_state(index):
    index = max(0, min(index, TOTAL_FRAMES - 1))
    if index < HOLD_FRAMES:
        return 0, Q(0)
    index -= HOLD_FRAMES
    if index < MOVE_FRAMES:
        return 1, _ease(index, MOVE_FRAMES)
    index -= MOVE_FRAMES
    if index < HOLD_FRAMES:
        return 2, Q(1)
    index -= HOLD_FRAMES
    if index < MOVE_FRAMES:
        return 3, _ease(index, MOVE_FRAMES)
    return 4, Q(1)


def subtitle_for_frame(index):
    return SUBTITLES[frame_state(index)[0]]


def _region():
    constraints = ((Q(1), Q(2)), (Q(1), Q(1)),
                   (Q(1), Q(0)), (Q(0), Q(1)))
    bounds = (Q(32), Q(20), Q(21), Q(20))
    points = vertices(LP.build(c=(0, 0), A=constraints, b=bounds))
    coords = [(float(t), float(f)) for t, f in points]
    center = (sum(t for t, _ in coords) / len(coords),
              sum(f for _, f in coords) / len(coords))
    return sorted(coords, key=lambda p: math.atan2(p[1] - center[1],
                                                    p[0] - center[0]))


REGION = _region()
ROW_LABEL_ANCHORS = ((Q(16), Q(8)), (Q(18), Q(2)))
LIMITS = {2: "lathe", 3: "press", 1: "5-ply reaches zero"}


def term_text(variable, coefficient):
    sign = "+" if coefficient > 0 else "−"
    return f" {sign} {coefficient_text(variable, abs(coefficient))}"


def dictionary_rows(iteration):
    state = iteration.dictionary
    basis = iteration.basis
    for row, column in enumerate(basis):
        yield column, state.x_B[row], tuple(-v for v in state.rows[row])
    yield None, iteration.value, state.reduced_costs


def equation_text(iteration, variables):
    return "\n".join(
        f"{'z' if column is None else variables[column]} = {fraction_text(constant)}"
        + "".join(term_text(variables[j], coeff) for j, coeff in enumerate(coeffs)
                  if j not in iteration.basis and coeff)
        for column, constant, coeffs in dictionary_rows(iteration)
    )


def dictionary_text(iteration):
    return equation_text(iteration, VARIABLES)


def basis_text(iteration):
    return f"basis: {', '.join(VARIABLES[i] for i in iteration.basis)}"


def interpolate(start, end, progress):
    return tuple(a + (b - a) * progress for a, b in zip(start, end))


def live_text(value):
    return fraction_text(value) if value.denominator <= 12 else f"≈{float(value):.1f}"


def draw_dictionary(ax, iteration, variables, current, value, *, leaving=None, entering=None):
    ax.axis("off")
    ax.text(0, 0.98, f"basis: {', '.join(variables[j] for j in iteration.basis)}",
            transform=ax.transAxes, va="top", color=TEXT_DIM, fontsize=10)
    ax.text(0.79, 0.98, "now", transform=ax.transAxes, va="top",
            color=PLAN, fontsize=10, weight="semibold")
    scale = 10.5 * 0.60 / (72 * ax.get_position().width * ax.figure.get_figwidth())
    for i, (column, constant, coeffs) in enumerate(dictionary_rows(iteration)):
        y = 0.76 - 0.19 * i
        name = "z" if column is None else variables[column]
        anchors = (name, f" = {fraction_text(constant)}")
        terms = [(anchors[0], WARN if column is not None and column == leaving else TEXT),
                 (anchors[1], TEXT)]
        for j, coeff in enumerate(coeffs):
            if j not in iteration.basis and coeff:
                terms.append((term_text(variables[j], coeff), PLAN if j == entering else TEXT))
        x = 0.0
        for word, color in terms:
            ax.text(x, y, word, transform=ax.transAxes, color=color,
                    fontsize=10.5, va="center")
            x += scale * len(word)
        actual = value if column is None else current[column]
        color = WARN if column is not None and column == leaving else PLAN
        ax.text(0.79, y, live_text(actual), transform=ax.transAxes,
                color=color, fontsize=10.5, va="center")
        ax.plot([0, 0.97], [y - 0.09, y - 0.09], transform=ax.transAxes,
                color=HAIRLINE, lw=0.5)


def pivot_frame(index):
    stage, progress = frame_state(index)
    step = stage // 2
    iteration = WALK.steps[step]
    current = (interpolate(iteration.x, WALK.steps[step + 1].x, progress)
               if stage in (1, 3) else iteration.x)
    return stage, step, iteration, current


def draw_pivot_geometry(ax, step, iteration, current):
    style(ax, xlabel="3-ply batches t", ylabel="5-ply batches f")
    ax.set(xlim=(-0.8, 21), ylim=(-0.8, 20), xticks=range(0, 21, 4),
           yticks=range(0, 21, 4))
    ax.set_aspect("equal", adjustable="box")
    ax.add_patch(Polygon(REGION, closed=True, facecolor=PLAN, alpha=0.12,
                         edgecolor="none", zorder=1))
    walls = [((0, 21), (16, 5.5)), ((0, 21), (20, -1))]
    for i, ((xs, ys), anchor, label) in enumerate(zip(walls, ROW_LABEL_ANCHORS, ("lathe", "press"))):
        selected = iteration.pivot.leaving == i + 2
        color = WARN if selected else TEXT_DIM
        ax.plot(xs, ys, color=color, lw=2 if selected else 1, zorder=3)
        ax.annotate(label + (" · limit" if selected else ""), anchor,
                    xytext=(4, 8 if i == 0 else -13), textcoords="offset points",
                    fontsize=9, color=color, ha="right",
                    bbox=dict(facecolor=SURFACE, edgecolor="none", pad=1), zorder=9)
    ax.axhline(0, color=HAIRLINE, lw=0.9)
    ax.axvline(0, color=HAIRLINE, lw=0.9)
    point = current[:2]
    path = (*POINTS[:step + 1], point)
    ax.plot(*zip(*path), color=PLAN, lw=2.3, zorder=5)
    if step < len(POINTS) - 1:
        target = POINTS[step + 1]
        ax.plot(*zip(point, target), color=PLAN, lw=1.4, ls="--", zorder=4)
        ax.plot(*target, "o", mfc=SURFACE, mec=WARN, mew=1.4, ms=7, zorder=6)
        anchor = (F_EDGE_LABEL_ANCHOR, T_EDGE_LABEL_ANCHOR)[step]
        entering = VARIABLES[iteration.pivot.entering]
        ax.annotate(f"+{entering}", anchor, xytext=(8, -11 if step else 0),
                    textcoords="offset points", color=PLAN, fontsize=10,
                    bbox=dict(facecolor=SURFACE, edgecolor="none", pad=1), zorder=9)
    ax.plot(*point, "o", color=PLAN, mec=SURFACE, mew=1.4, ms=8, zorder=8)


def draw_primal_ratio(ax, iteration, current):
    ax.axis("off")
    pivot = iteration.pivot
    if pivot.entering is None:
        ax.text(0, 0.76, "Neither nonbasic slack can increase z.",
                color=TEXT, fontsize=10, transform=ax.transAxes)
        ax.text(0, 0.38, "The plan is optimal.", color=PLAN,
                fontsize=11, weight="semibold", transform=ax.transAxes)
        return
    entering = VARIABLES[pivot.entering]
    leaving = VARIABLES[pivot.leaving]
    ax.text(0, 1, f"Ratio test · how far can {entering} grow?",
            transform=ax.transAxes, va="top", fontsize=10, color=TEXT)
    ratios = [(var, limit) for var, limit in zip(iteration.basis, pivot.ratios)
              if limit is not None]
    longest = max(limit for _, limit in ratios)
    for i, (var, limit) in enumerate(ratios):
        y = 0.65 - i * 0.22
        color = WARN if var == pivot.leaving else TEXT_DIM
        ax.text(0, y, LIMITS[var], color=color, fontsize=9, va="center",
                transform=ax.transAxes)
        ax.plot([0.39, 0.39 + 0.38 * float(limit / longest)], [y, y],
                transform=ax.transAxes, color=color, lw=5, solid_capstyle="butt")
        ax.text(0.80, y, fraction_text(limit), va="center", color=color,
                transform=ax.transAxes, fontsize=10)
    reached = current[pivot.leaving] == 0
    event = f"{leaving} reaches zero and leaves" if reached else f"{leaving} leaves when {entering} = {pivot.theta}"
    ax.text(0, 0.07, event, color=WARN, fontsize=10, transform=ax.transAxes)


def pivot_gif():
    fig, ax = figure(12.0, 6.2)
    ax.set_position((0.08, 0.19, 0.37, 0.61))
    panel = fig.add_axes((0.51, 0.39, 0.44, 0.42))
    ratio = fig.add_axes((0.51, 0.13, 0.44, 0.23))
    fig.text(0.08, 0.95, TITLE, fontsize=14, color=TEXT, weight="semibold")
    subtitle = fig.text(0.08, 0.89, "", fontsize=10, color=TEXT_DIM)
    plan = fig.text(0.08, 0.075, "", fontsize=10, color=PLAN)
    entering = fig.text(0.51, 0.075, "", fontsize=10, color=PLAN)

    def update(index):
        stage, step, iteration, current = pivot_frame(index)
        pivot = iteration.pivot
        value = sum(a * x for a, x in zip(MILL_C, current))
        subtitle.set_text(SUBTITLES[stage])
        for axes in (ax, panel, ratio):
            axes.clear()
        draw_pivot_geometry(ax, step, iteration, current)
        draw_dictionary(panel, iteration, VARIABLES, current, value,
                        entering=pivot.entering, leaving=pivot.leaving)
        draw_primal_ratio(ratio, iteration, current)
        t, f = map(live_text, current[:2])
        plan.set_text(f"plan ({t}, {f})  ·  z = {live_text(value)}")
        entering.set_text("" if pivot.entering is None else
                          f"{VARIABLES[pivot.entering]} enters  ·  now {live_text(current[pivot.entering])}")
        return []

    animate(fig, update, TOTAL_FRAMES, OUT / "pivot.gif", fps=12, hold=3.0,
            preserve_colors=(PLAN, PRICE, WARN))


if __name__ == "__main__":
    pivot_gif()
