"""The mill's value roof and its Fourier–Motzkin shadow."""

from fractions import Fraction as Q
from math import atan2
from pathlib import Path

from mpl_toolkits.mplot3d import proj3d
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

from illuminate.draw import (HAIRLINE, PLAN, PRICE, SURFACE, TEXT, TEXT_DIM,
                             animate, figure, style)
from linprog import mill
from linprog.elimination import Row, project
from linprog.lp import LP, vertices

try:
    from .scene import Stages
except ImportError:
    from scene import Stages

OUT = Path(__file__).resolve().parents[1] / "chapters/17-shadows"
TITLE = "A whole fibre casts one point"
VALUE = tuple(mill.MILL.c)
WALL_T = max(point[0] for point in vertices(mill.MILL)) + Q(3)


def _basis(index, size=5):
    return tuple(Q(int(index == j)) for j in range(size))


SOURCE_ROWS = (
    Row((mill.MILL.A[0][0], mill.MILL.A[0][1], Q(0)),
        mill.MILL.b[0], _basis(0)),
    Row((mill.MILL.A[1][0], mill.MILL.A[1][1], Q(0)),
        mill.MILL.b[1], _basis(1)),
    Row((Q(-1), Q(0), Q(0)), Q(0), _basis(2)),
    Row((Q(0), Q(-1), Q(0)), Q(0), _basis(3)),
    Row((-VALUE[0], -VALUE[1], Q(1)), Q(0), _basis(4)),
)
SHADOW_ROWS = tuple(project(SOURCE_ROWS, (1, 2)))
SHADOW_LP = LP.build(
    (0, 0), [row.coeffs for row in SHADOW_ROWS],
    [row.rhs for row in SHADOW_ROWS],
)
SHADOW_CORNERS = tuple(vertices(SHADOW_LP))


def _fmt(value):
    value = Q(value)
    return str(value.numerator) if value.denominator == 1 else str(value)


def _row_with_multipliers(mult):
    return next(row for row in SHADOW_ROWS if row.mult == mult)


def _line_anchor(row):
    endpoints = [
        point for point in SHADOW_CORNERS
        if sum((a * x for a, x in zip(row.coeffs, point)), Q(0)) == row.rhs
    ]
    assert len(endpoints) == 2
    return tuple((a + b) / 2 for a, b in zip(*endpoints))


def _formula(row):
    f_coefficient, v_coefficient = row.coeffs
    if v_coefficient == 0:
        return f"f = {_fmt(row.rhs / f_coefficient)}"
    f_ratio = f_coefficient / v_coefficient
    right = row.rhs / v_coefficient
    if f_ratio == 0:
        expression = "v"
    else:
        sign = "+" if f_ratio > 0 else "−"
        magnitude = abs(f_ratio)
        term = "f" if magnitude == 1 else f"{_fmt(magnitude)}f"
        expression = f"v {sign} {term}"
    return f"{expression} = {_fmt(right)}"


def _certificate(row):
    names = ("lathe", "press", "t ≥ 0", "f ≥ 0", "value")
    terms = []
    for multiplier, name in zip(row.mult, names):
        if multiplier:
            terms.append(name if multiplier == 1
                         else f"{_fmt(multiplier)} × {name}")
    return " + ".join(terms)


_basis0 = _basis(0)
_basis1 = _basis(1)
_basis2 = _basis(2)
_basis3 = _basis(3)
_basis4 = _basis(4)
_boundary_rows = (
    _row_with_multipliers(_basis3),
    _row_with_multipliers(tuple(a + b for a, b in
                                zip(_basis0, _basis2))),
    _row_with_multipliers(tuple(3 * a + b for a, b in
                                zip(_basis0, _basis4))),
    _row_with_multipliers(tuple(3 * a + b for a, b in
                                zip(_basis1, _basis4))),
)
SHADOW_BOUNDARY_SEGMENTS = tuple(
    tuple(point for point in SHADOW_CORNERS
          if sum((a * x for a, x in zip(row.coeffs, point)), Q(0)) == row.rhs)
    for row in _boundary_rows
)
SHADOW_BOUNDARY_LABELS = tuple(
    (f"{_formula(row)}\n{_certificate(row)}", row, _line_anchor(row))
    for row in _boundary_rows
)

PLAN_POINT, PLAN_VALUE = mill.BEST, mill.BEST_VALUE
SHADOW_TOP = (PLAN_POINT[1], PLAN_VALUE)
ROOF_LABEL_ANCHOR = (Q(10), Q(2), mill.MILL.value((Q(10), Q(2))))
V_FIXED = Q(78)
TRACKED_POINT = (SHADOW_TOP[0], V_FIXED)


def fibre_bounds(point):
    f, v = point
    return tuple(
        (row.rhs - a_f * f - a_v * v) / a_t
        for row in SOURCE_ROWS
        for a_t, a_f, a_v in (row.coeffs,)
        if a_t
    )


TRACKED_BOUNDS = fibre_bounds(TRACKED_POINT)
FIBRE_START, FIBRE_END = max(TRACKED_BOUNDS[2:]), min(TRACKED_BOUNDS[:2])


def _ordered(points):
    cx = sum((point[0] for point in points), Q(0)) / len(points)
    cy = sum((point[1] for point in points), Q(0)) / len(points)
    return tuple(sorted(points, key=lambda point: atan2(
        float(point[1] - cy), float(point[0] - cx)
    )))


SHADOW_POLYGON = _ordered(SHADOW_CORNERS)
MILL_POLYGON = _ordered(vertices(mill.MILL))
STAGES = Stages((0, 14), (16, 10), (22, 0), (24, 10), (18, 24))
SHADOW_XLIM = (-3, 20)
SHADOW_YLIM = (-4, 101)


def point_label(point):
    return f"({point[0]}, {point[1]})"


def _poly3(points):
    return [(float(t), float(f), float(v)) for t, f, v in points]


def _draw_3d(ax, elevation, azimuth, trace, cast, head_on):
    ax.clear()
    ax.set_xlim(0, float(WALL_T + 1))
    ax.set_ylim(0, float(max(f for _, f in MILL_POLYGON) + 2))
    ax.set_zlim(0, float(max(v for _, v in SHADOW_CORNERS) + 16))
    ax.set_box_aspect((1.35, 1, 0.95))
    ax.set_proj_type("ortho")
    ax.view_init(elev=0 if head_on else elevation, azim=0 if head_on else azimuth)
    ax.set_xlabel("" if head_on else "3-ply batches t", color=TEXT_DIM, labelpad=5, fontsize=8)
    ax.set_ylabel("5-ply batches f", color=TEXT_DIM, labelpad=5, fontsize=8)
    ax.set_zlabel("value v", color=TEXT_DIM, labelpad=4, fontsize=8)
    ax.set_xticks(() if head_on else (0, 8, 16, 24))
    ax.set_yticks((0, 8, 16))
    ax.set_zticks((0, 40, 80))
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.pane.set_facecolor(SURFACE)
        axis.pane.set_edgecolor(HAIRLINE)
        axis._axinfo["grid"]["color"] = HAIRLINE

    base = [(t, f, Q(0)) for t, f in MILL_POLYGON]
    roof = [(t, f, mill.MILL.value((t, f))) for t, f in MILL_POLYGON]
    faces = [base, roof]
    for i in range(len(base)):
        j = (i + 1) % len(base)
        faces.append([base[i], base[j], roof[j], roof[i]])
    if not head_on:
        ax.add_collection3d(Poly3DCollection(
            [_poly3(face) for face in faces],
            facecolors=PLAN, edgecolors=PLAN, linewidths=0.75, alpha=0.12,
        ))
        ax.add_collection3d(Poly3DCollection(
            [_poly3(roof)], facecolors=PLAN, edgecolors=PLAN,
            linewidths=1.25, alpha=0.22,
        ))

    wall = [(WALL_T, f, v) for f, v in SHADOW_POLYGON]
    ax.add_collection3d(Poly3DCollection(
        [_poly3(wall)], facecolors=PRICE, edgecolors=PRICE,
        linewidths=1.0, alpha=0.18,
    ))
    for endpoints in SHADOW_BOUNDARY_SEGMENTS:
        ax.plot([float(WALL_T), float(WALL_T)],
                [float(endpoints[0][0]), float(endpoints[1][0])],
                [float(endpoints[0][1]), float(endpoints[1][1])],
                color=PRICE, linewidth=1.55, zorder=8)

    if trace is not None:
        f, v = map(float, TRACKED_POINT)
        start, end, wall = map(float, (FIBRE_START, FIBRE_END, WALL_T))
        if not head_on:
            tip = start + (end - start) * trace
            ax.plot((start, tip), (f, f), (v, v), color=PLAN, lw=4, zorder=11)
            ax.plot((start, tip), (f, f), (v, v), "o", color=PLAN,
                    mec=SURFACE, mew=1.2, ms=7, zorder=12)
            if cast is not None:
                cast_tip = end + (wall - end) * cast
                ax.plot((end, cast_tip), (f, f), (v, v), color=PLAN,
                        lw=1.5, ls="--", zorder=10)
                ax.plot((cast_tip,), (f,), (v,), "o", color=PLAN,
                        mec=SURFACE, mew=1.2, ms=8, zorder=13)
        else:
            ax.plot((wall,), (f,), (v,), "o", color=PLAN, mec=SURFACE,
                    mew=1.2, ms=8, zorder=13)


def mark_tracked_point(ax, point, color=PLAN):
    ax.plot(*point, "o", color=color, mec=SURFACE, mew=1.4, ms=9, zorder=10)


def _draw_shadow(ax, show_labels):
    ax.clear()
    style(ax, xlabel="5-ply batches f", ylabel="value v")
    ax.set_xlim(*SHADOW_XLIM)
    ax.set_ylim(*SHADOW_YLIM)
    ax.set_xticks((0, 4, 8, 12, 16, 20))
    ax.set_yticks((0, 20, 40, 60, 80, 100))
    polygon = [(float(f), float(v)) for f, v in SHADOW_POLYGON]
    ax.fill([p[0] for p in polygon], [p[1] for p in polygon],
            color=PRICE, alpha=0.16, zorder=1)
    closed = polygon + [polygon[0]]
    ax.plot([p[0] for p in closed], [p[1] for p in closed],
            color=PRICE, linewidth=1.45, zorder=3)
    mark_tracked_point(ax, TRACKED_POINT)
    if not show_labels:
        return

    offsets = ((12, 0), (-12, 0), (25, -35), (-12, -31))
    alignments = ("left", "right", "left", "right")
    for (text, _, anchor), offset, alignment in zip(
            SHADOW_BOUNDARY_LABELS, offsets, alignments):
        ax.annotate(
            text, xy=tuple(map(float, anchor)), xytext=offset,
            textcoords="offset points", color=PRICE, fontsize=7.1,
            ha=alignment, va="center",
            bbox=dict(boxstyle="square,pad=0.16", facecolor=SURFACE,
                      edgecolor=PRICE, linewidth=0.55),
            arrowprops=dict(arrowstyle="-", color=PRICE, linewidth=0.65),
            zorder=9,
        )

    ax.plot([float(SHADOW_TOP[0])], [float(SHADOW_TOP[1])], "o",
            color=PRICE, markeredgecolor=SURFACE, markeredgewidth=1.4,
            markersize=8, zorder=10)
    ax.annotate(
        f"top {point_label(SHADOW_TOP)}",
        xy=tuple(map(float, SHADOW_TOP)), xytext=(-10, 18),
        textcoords="offset points", color=PRICE, fontsize=8,
        ha="right",
        bbox=dict(boxstyle="square,pad=0.16", facecolor=SURFACE,
                  edgecolor=PRICE, linewidth=0.55),
        arrowprops=dict(arrowstyle="-", color=PRICE, linewidth=0.65),
        zorder=11,
    )


def _flat_position(ax):
    ax.apply_aspect()
    projection = ax.get_proj()
    projected = [proj3d.proj_transform(float(WALL_T), f, v, projection)[:2]
                 for f, v in zip(SHADOW_XLIM, SHADOW_YLIM)]
    display = ax.transData.transform(projected)
    (left, bottom), (right, top) = ax.figure.transFigure.inverted().transform(display)
    return left, bottom, right - left, top - bottom


def shadow_gif():
    fig, blank = figure(10.8, 6.2)
    fig.delaxes(blank)
    ax3d = fig.add_axes((0.29, 0.11, 0.68, 0.74), projection="3d")
    final_position = (0.40, 0.16, 0.55, 0.66)
    ax2d = fig.add_axes(final_position)
    _draw_3d(ax3d, 0, 0, 1, 1, True)
    flat_position = _flat_position(ax3d)
    ax2d.set_visible(False)
    fig.text(0.07, 0.94, TITLE,
             fontsize=14, color=TEXT, weight="semibold")
    subtitle = fig.text(0.07, 0.88, "", fontsize=10, color=TEXT_DIM)
    point = fig.text(0.07, 0.70, "", fontsize=11, color=PLAN, weight="semibold")
    note = fig.text(0.07, 0.63, "", fontsize=10, color=TEXT_DIM, va="top",
                    linespacing=1.6)

    def update(i):
        stage, progress = STAGES(i)
        turning = progress if stage == 3 else 0
        head_on = stage == 3 and progress > 0.97
        ax3d.set_visible(stage < 4)
        ax2d.set_visible(stage == 4)
        if stage < 4:
            trace = None if stage == 0 else progress if stage == 1 else 1
            cast = None if stage < 2 else progress if stage == 2 else 1
            _draw_3d(ax3d, 25 * (1 - turning), -59 * (1 - turning),
                     trace, cast, head_on)
        else:
            ax2d.set_position(tuple(a + (b - a) * progress
                                    for a, b in zip(flat_position, final_position)))
            _draw_shadow(ax2d, progress == 1)

        subtitle.set_text((
            "Start with all plans under the value roof.",
            "Fix f and v. Trace the possible t values along one fibre.",
            "Cast the fibre straight along the t axis onto the shadow plane.",
            "Look along t: the whole fibre collapses to one point.",
            "The shadow keeps (f, v), not the t values behind it.",
        )[stage])
        point.set_text("" if stage == 0 else f"(f, v) = {point_label(TRACKED_POINT)}")
        note.set_text((
            f"roof: v = {VALUE[0]}t + {VALUE[1]}f",
            f"same f and v throughout\n{FIBRE_START} ≤ t ≤ {FIBRE_END}",
            "only t changes along\nthe projection line",
            "every t on the fibre\nhas the same image",
            f"behind this point:\n{FIBRE_START} ≤ t ≤ {FIBRE_END}\n\nNext: which bounds\nmake that interval?",
        )[stage])
        return []

    animate(fig, update, STAGES.total, OUT / "shadow.gif", fps=12, hold=3.0,
            preserve_colors=(PLAN, PRICE))


if __name__ == "__main__":
    shadow_gif()
