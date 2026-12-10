"""Watch the t bounds meet, and disappear, as f crosses the shadow."""

from fractions import Fraction as Q
from pathlib import Path

from illuminate.draw import (HAIRLINE, PLAN, PRICE, TEXT, TEXT_DIM,
                             animate, figure, style)
from linprog import mill

try:
    from .fig09a_shadow import (SHADOW_POLYGON, SHADOW_ROWS, TRACKED_POINT,
                                V_FIXED, fibre_bounds, mark_tracked_point)
    from .scene import Stages
except ImportError:
    from fig09a_shadow import (SHADOW_POLYGON, SHADOW_ROWS, TRACKED_POINT,
                               V_FIXED, fibre_bounds, mark_tracked_point)
    from scene import Stages

OUT = Path(__file__).resolve().parents[1] / "chapters/09-shadows"
VALUE = tuple(mill.MILL.c)


def _fraction(value):
    return value if isinstance(value, Q) else Q(
        str(value) if isinstance(value, float) else value
    )


def _intersection_f(first, second):
    """The f coordinate where two boundary rows meet."""
    a1, b1 = first.coeffs
    a2, b2 = second.coeffs
    determinant = a1 * b2 - a2 * b1
    return (first.rhs * b2 - second.rhs * b1) / determinant


_f_limit = next(row for row in SHADOW_ROWS
                if row.coeffs[0] > 0 and row.coeffs[1] == 0
                and row.mult[0] > 0)
_value_upper = next(row for row in SHADOW_ROWS
                    if row.coeffs[0] > 0 and row.coeffs[1] > 0)
_value_press = next(row for row in SHADOW_ROWS
                    if row.coeffs[0] < 0 and row.coeffs[1] > 0)
HOLD_VALUES = (
    (mill.MILL.b[1] * VALUE[0]
     - mill.MILL.A[1][0] * V_FIXED)
    / (VALUE[0] * mill.MILL.A[1][1]
       - mill.MILL.A[1][0] * VALUE[1]),
    _intersection_f(_value_upper, _value_press),
    _f_limit.rhs / _f_limit.coeffs[0],
)
HOLD_VALUES = tuple(map(Q, HOLD_VALUES))
HOLD_VALUES += (HOLD_VALUES[-1] + 1,)
END_F = HOLD_VALUES[-1] + 1

STAGES = Stages((20, 0), (0, 12), (12, 0), (0, 12), (16, 0),
                (0, 12), (4, 0), (0, 12), (4, 8))
HANDOFF = Stages((0, 28), (18, 0))


def pair_marker_anchors(f):
    lathe, press, zero, value = fibre_bounds(shadow_point_anchor(f))
    return zero, value, lathe, press


def bounds_for_f(f):
    anchors = pair_marker_anchors(f)
    return max(anchors[:2]), min(anchors[2:])


def shadow_point_anchor(f):
    return _fraction(f), V_FIXED


def _interpolated_f(frame):
    stage, progress = STAGES(frame)
    progress = Q(str(progress))
    if stage == 0:
        return HOLD_VALUES[0] * progress
    if stage == 1:
        return HOLD_VALUES[0]
    if stage == 2:
        return HOLD_VALUES[0] + (HOLD_VALUES[1] - HOLD_VALUES[0]) * progress
    if stage == 3:
        return HOLD_VALUES[1]
    if stage == 4:
        return HOLD_VALUES[1] + (HOLD_VALUES[2] - HOLD_VALUES[1]) * progress
    if stage == 5:
        return HOLD_VALUES[2]
    if stage == 6:
        return HOLD_VALUES[2] + (HOLD_VALUES[3] - HOLD_VALUES[2]) * progress
    if stage == 7:
        return HOLD_VALUES[3]
    return HOLD_VALUES[3] + (END_F - HOLD_VALUES[3]) * progress


def f_at(frame):
    return _interpolated_f(min(frame, STAGES.total - 1))


def displayed_f(frame):
    if frame >= HANDOFF.total:
        return f_at(frame - HANDOFF.total)
    stage, progress = HANDOFF(frame)
    return TRACKED_POINT[0] * (1 - Q(str(progress))) if stage else TRACKED_POINT[0]


def _fmt(value):
    value = _fraction(value)
    if value.denominator <= 12:
        return str(value)
    return f"{float(value):.1f}"


def _is_in_shadow(point):
    f, v = point
    return f >= 0 and all(
        row.coeffs[0] * f + row.coeffs[1] * v <= row.rhs
        for row in SHADOW_ROWS
    )


def pair_comparisons(f):
    bounds = pair_marker_anchors(f)
    return tuple(tuple((lower, upper) for upper in bounds[2:]) for lower in bounds[:2])


def _draw_pairs(ax, comparisons):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")
    for i, label in enumerate(("Lathe upper", "Press upper")):
        ax.text(0.49 + i * 0.35, 0.86, label, ha="center", color=TEXT_DIM, fontsize=9.5)
    for i, label in enumerate(("Zero lower", "Value lower")):
        ax.text(0.02, 0.62 - i * 0.31, label, va="center", color=TEXT_DIM, fontsize=9.5)

    binding = (max(row[0][0] for row in comparisons),
               min(upper for _, upper in comparisons[0]))
    for i, row in enumerate(comparisons):
        for j, (lower, upper) in enumerate(row):
            passed = lower <= upper
            color = PRICE if not passed else PLAN
            lhs, rhs = _fmt(lower), _fmt(upper)
            if lhs == rhs and lower != upper:
                lhs, rhs = f"{float(lower):.3f}", f"{float(upper):.3f}"
            symbol = "≤" if passed else ">"
            ax.text(0.49 + j * 0.35, 0.62 - i * 0.31,
                    f"{lhs} {symbol if lhs != rhs or lower == upper else 'vs'} {rhs}\n"
                    + ("fits" if passed else "fails"),
                    ha="center", va="center", color=color, fontsize=10,
                    weight="semibold" if (lower, upper) == binding else "normal")
    for y in (0.77, 0.47, 0.16):
        ax.axhline(y, color=HAIRLINE, lw=0.6)


def _draw_bounds(ax, lower, upper):
    style(ax, xlabel="possible 3-ply batches t", grid=False)
    ax.set(xlim=(-5, 33), ylim=(-0.4, 0.4), yticks=[], xticks=range(-5, 34, 5))
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_position("zero")

    if lower <= upper:
        ax.plot((lower, upper), (0, 0), "o-", color=PLAN,
                lw=4, ms=6, solid_capstyle="round", zorder=4)
    else:
        ax.plot((upper, lower), (0, 0), "|--", color=PRICE, lw=1.5, ms=9, zorder=4)


def _draw_shadow(ax, point, feasible):
    style(ax, xlabel="5-ply batches f", ylabel="value v")
    ax.set(xlim=(-2, 20), ylim=(-3, 100), xticks=(0, 4, 8, 12, 16),
           yticks=(0, 20, 40, 60, 80, 100))
    closed = (*SHADOW_POLYGON, SHADOW_POLYGON[0])
    ax.fill(*zip(*closed), facecolor=PRICE, alpha=0.15, edgecolor="none", zorder=1)
    ax.plot(*zip(*closed), color=PRICE, lw=1.3, zorder=3)
    ax.axhline(V_FIXED, color=TEXT_DIM, lw=1, ls=(0, (4, 3)), zorder=4)
    mark_tracked_point(ax, point, PLAN if feasible else PRICE)


def pairs_gif():
    fig, blank = figure(11.6, 6.2)
    fig.delaxes(blank)
    pairs = fig.add_axes((0.065, 0.39, 0.42, 0.36))
    interval = fig.add_axes((0.07, 0.21, 0.40, 0.13))
    shadow = fig.add_axes((0.58, 0.21, 0.36, 0.54))
    fig.text(0.065, 0.94, "Every lower bound must fit under every upper bound",
             fontsize=14, color=TEXT, weight="semibold")
    subtitle = fig.text(0.065, 0.88, "", fontsize=10, color=TEXT_DIM)
    fig.text(0.065, 0.77, "Compare each lower ≤ upper", fontsize=11, color=TEXT)
    fig.text(0.58, 0.77, "Slice through the shadow", fontsize=11, color=TEXT)
    fig.text(0.07, 0.42, "Bold: largest lower against smallest upper",
             fontsize=9, color=TEXT_DIM)
    interval_note = fig.text(0.065, 0.065, "", fontsize=10, weight="semibold")
    point_note = fig.text(0.58, 0.065, "", fontsize=10, weight="semibold")

    def update(i):
        f = displayed_f(i)
        point = shadow_point_anchor(f)
        lower, upper = bounds_for_f(f)
        feasible = lower <= upper
        assert feasible == _is_in_shadow(point)
        for ax in (pairs, interval, shadow):
            ax.clear()
        _draw_pairs(pairs, pair_comparisons(f))
        _draw_bounds(interval, lower, upper)
        _draw_shadow(shadow, point, feasible)
        subtitle.set_text(
            "Start at the same blue point. Which t values cast it?"
            if i < HANDOFF.spec[0][1] else
            f"Keep v = {V_FIXED} fixed. Slide f and compare all four pairs."
        )
        interval_note.set_text(
            f"t interval: [{_fmt(lower)}, {_fmt(upper)}]"
            if feasible else "No t fits: at least one pair fails."
        )
        point_note.set_text(
            f"(f, v) = ({_fmt(f)}, {V_FIXED})  ·  " + ("in shadow" if feasible else "outside")
        )
        for note in (interval_note, point_note):
            note.set_color(PLAN if feasible else PRICE)
        return []

    animate(fig, update, HANDOFF.total + STAGES.total, OUT / "pairs.gif",
            fps=12, hold=3.0, preserve_colors=(PLAN, PRICE))


if __name__ == "__main__":
    pairs_gif()
