"""The mill's nonnegative plans fill a cone."""

from fractions import Fraction as Q
from pathlib import Path

from matplotlib.patches import Polygon

from illuminate.draw import (PLAN, PRICE, SURFACE, TEXT, TEXT_DIM,
                             animate, figure, style)

OUT = Path(__file__).resolve().parents[1] / "chapters/10-plan-or-proof"

COLUMN_T = (Q(1), Q(1))
COLUMN_F = (Q(2), Q(1))
CERTIFICATE_NORMAL = (Q(-1), Q(2))
TARGET_START = (Q(32), Q(20))
TARGET_END = (Q(32), Q(10))
TARGET_CONTROL = (Q(36), Q(15))
MAX_LATHE = Q(48)
MAX_PRESS = Q(32)
CONE_POLYGON = ((Q(0), Q(0)), (MAX_LATHE, MAX_LATHE / 2),
                (MAX_PRESS, MAX_PRESS))
COLUMN_LABEL_SCALES = (Q(16), Q(15))
COLUMN_LABEL_ANCHORS = tuple(
    tuple(scale * value for value in column)
    for scale, column in zip(COLUMN_LABEL_SCALES, (COLUMN_T, COLUMN_F))
)
WALL_LABEL_SCALE = Q(12)
WALL_LABEL_ANCHOR = tuple(WALL_LABEL_SCALE * value for value in COLUMN_F)
NORMAL_SCALE = Q(7)
NORMAL_ARROW_ANCHOR = tuple(NORMAL_SCALE * value
                            for value in CERTIFICATE_NORMAL)

HOLD_FRAMES = 36
MOVE_FRAMES = 48
FRAME_COUNT = 2 * HOLD_FRAMES + MOVE_FRAMES
OUTSIDE_HOLD_START = HOLD_FRAMES + MOVE_FRAMES


def _progress(frame):
    frame = max(0, min(int(frame), FRAME_COUNT - 1))
    if frame < HOLD_FRAMES:
        return Q(0)
    if frame < OUTSIDE_HOLD_START:
        u = Q(frame - HOLD_FRAMES, MOVE_FRAMES)
        return u * u * (3 - 2 * u)
    return Q(1)


def target_at(frame):
    s = _progress(frame)
    complement = 1 - s
    return tuple(
        complement ** 2 * start
        + 2 * complement * s * control
        + s ** 2 * end
        for start, control, end in
        zip(TARGET_START, TARGET_CONTROL, TARGET_END)
    )


def decomposition_at(frame):
    lathe, press = target_at(frame)
    return 2 * press - lathe, lathe - press


def target_is_in_cone(frame):
    t, f = decomposition_at(frame)
    return t >= 0 and f >= 0


def parallelogram_vertices(frame):
    t, f = decomposition_at(frame)
    return ((Q(0), Q(0)), (t, t),
            (t + 2 * f, t + f), (2 * f, f))


def target_label_anchor(frame):
    return target_at(frame)


def _fmt(value):
    value = Q(value)
    if value.denominator == 1:
        return str(value.numerator)
    return f"{float(value):.1f}" if abs(value) >= Q(1, 20) else f"{float(value):.2g}"


def _arrow(ax, end, color, linewidth=1.7, mutation_scale=12):
    ax.annotate(
        "", xy=tuple(map(float, end)), xytext=(0, 0),
        arrowprops=dict(arrowstyle="-|>", color=color, linewidth=linewidth,
                        mutation_scale=mutation_scale, shrinkA=0, shrinkB=0),
        zorder=6,
    )


def certificate_products(frame):
    return tuple(sum(y * x for y, x in zip(CERTIFICATE_NORMAL, column))
                 for column in (COLUMN_T, COLUMN_F, target_at(frame)))


def _draw_cone(ax):
    style(ax, xlabel="lathe hours L", ylabel="press hours P")
    xmin, xmax = -15, float(MAX_LATHE + 4)
    ymin, ymax = -3, float(MAX_PRESS + 2)
    ax.set(xlim=(xmin, xmax), ylim=(ymin, ymax), xticks=range(-10, 51, 10),
           yticks=range(0, 31, 10), aspect="equal")
    cone = (CONE_POLYGON[0], (xmax, xmax / 2), (xmax, ymax), (ymax, ymax))
    ax.add_patch(Polygon(cone, closed=True, facecolor=PLAN, alpha=0.12,
                         edgecolor="none", zorder=1))
    for end in (CONE_POLYGON[2], CONE_POLYGON[1]):
        _arrow(ax, end, PLAN, linewidth=1.5)
    for anchor, offset, label in zip(
        COLUMN_LABEL_ANCHORS, ((-12, 12), (42, 23)), ("a₁ = (1, 1)", "a₂ = (2, 1)")
    ):
        ax.annotate(label, anchor, xytext=offset, textcoords="offset points",
                    ha="right" if offset[0] < 0 else "left", fontsize=9, color=PLAN,
                    bbox=dict(facecolor=SURFACE, edgecolor="none", pad=1), zorder=9)


def _draw_plan(ax, frame):
    vertices = parallelogram_vertices(frame)
    ax.add_patch(Polygon(vertices, closed=True, facecolor=PLAN, alpha=0.18,
                         edgecolor=PLAN, linewidth=1.5, zorder=4))
    _arrow(ax, vertices[1], PLAN, linewidth=2)
    _arrow(ax, vertices[3], PLAN, linewidth=2)


def _draw_certificate(ax, b):
    ax.axline((0, 0), slope=float(COLUMN_F[1] / COLUMN_F[0]), color=PRICE,
              lw=1.9, ls=(0, (5, 3)), zorder=7)
    ax.annotate("2P − L = 0", WALL_LABEL_ANCHOR, xytext=(-8, -33),
                textcoords="offset points", ha="right", color=PRICE, fontsize=9,
                bbox=dict(facecolor=SURFACE, edgecolor="none", pad=1),
                arrowprops=dict(arrowstyle="-", color=PRICE, lw=0.7), zorder=9)
    _arrow(ax, NORMAL_ARROW_ANCHOR, PRICE, linewidth=2)
    ax.annotate("y", NORMAL_ARROW_ANCHOR, xytext=(-4, 7),
                textcoords="offset points", ha="right", color=PRICE, fontsize=11)
    ax.plot((b[0], b[0]), (b[1], b[0] / 2), color=PRICE, lw=1.7, zorder=6)
    ax.plot(b[0], b[0] / 2, "o", mfc=SURFACE, mec=PRICE, ms=5, zorder=8)


def _draw(ax, frame):
    _draw_cone(ax)
    b = target_at(frame)
    reachable = target_is_in_cone(frame)
    if reachable:
        _draw_plan(ax, frame)
    else:
        _draw_certificate(ax, b)

    _arrow(ax, b, TEXT, linewidth=1.9)
    ax.plot(*b, "o", color=TEXT, mec=SURFACE, mew=1.2, ms=8, zorder=10)
    ax.annotate("b", b, xytext=(7, -11), textcoords="offset points",
                color=TEXT, fontsize=11, weight="semibold", zorder=11)


def cone_gif():
    fig, ax = figure(11.5, 6.0)
    ax.set_position((0.075, 0.15, 0.56, 0.66))
    fig.text(0.07, 0.94, "Cross the cone boundary: from plan to proof",
             fontsize=14, color=TEXT, weight="semibold")
    subtitle = fig.text(0.07, 0.88, "", fontsize=10, color=TEXT_DIM)
    target = fig.text(0.68, 0.73, "", fontsize=11, color=TEXT)
    status = fig.text(0.68, 0.64, "", fontsize=12, weight="semibold")
    details = fig.text(0.68, 0.58, "", fontsize=10, va="top", linespacing=1.6)
    explanation = fig.text(0.68, 0.30, "", fontsize=10, color=TEXT_DIM,
                           va="top", linespacing=1.5)

    def update(i):
        frame = min(i, FRAME_COUNT - 1)
        ax.clear()
        _draw(ax, frame)
        b = target_at(frame)
        t, f = decomposition_at(frame)
        target.set_text(f"target b = ({_fmt(b[0])}, {_fmt(b[1])})")
        if target_is_in_cone(frame):
            subtitle.set_text("Look for a nonnegative combination of the two blue columns.")
            status.set_text("Reachable")
            status.set_color(PLAN)
            details.set_color(PLAN)
            details.set_text(f"b = t a₁ + f a₂\nt = {_fmt(t)}, f = {_fmt(f)}\nBoth weights are ≥ 0.")
            explanation.set_text("The blue cone contains\nevery nonnegative combination.")
        else:
            ya1, ya2, yb = certificate_products(frame)
            y_l, y_p = CERTIFICATE_NORMAL
            subtitle.set_text("The instant b leaves the cone, the rust line separates it from every plan.")
            status.set_text("Farkas certificate")
            status.set_color(PRICE)
            details.set_color(PRICE)
            details.set_text(
                f"y = ({_fmt(y_l)}, {_fmt(y_p)})\n"
                f"y · a₁ = {ya1} ≥ 0\n"
                f"y · a₂ = {ya2} ≥ 0\n"
                f"y · b  = {_fmt(yb)} < 0"
            )
            explanation.set_text("All plans have 2P − L ≥ 0.\nb has too few press hours.")
        return []

    animate(fig, update, FRAME_COUNT, OUT / "cone.gif", fps=12, hold=3.0,
            preserve_colors=(PLAN, PRICE))


if __name__ == "__main__":
    cone_gif()
