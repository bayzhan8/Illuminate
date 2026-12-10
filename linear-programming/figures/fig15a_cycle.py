"""Draw the six-pivot cycle and the branch taken by Bland's rule."""

from fractions import Fraction as Q
import math

from matplotlib.patches import Circle, FancyArrowPatch

from illuminate.draw import (HAIRLINE, PLAN, PLAN_FILL, SURFACE, TEXT, TEXT_DIM,
                             WARN, animate, chapter_dir, figure, style)
from linprog.simplex import simplex

OUT = chapter_dir("15-cycling")

A = (
    (Q(1, 2), Q(-11, 2), Q(-5, 2), Q(9), Q(1), Q(0), Q(0)),
    (Q(1, 2), Q(-3, 2), Q(-1, 2), Q(1), Q(0), Q(1), Q(0)),
    (Q(1), Q(0), Q(0), Q(0), Q(0), Q(0), Q(1)),
)
B = (Q(0), Q(0), Q(1))
C = (Q(10), Q(-57), Q(-9), Q(-24), Q(0), Q(0), Q(0))
START_BASIS = (4, 5, 6)
VARIABLE_LABELS = ("x₁", "x₂", "x₃", "x₄", "x₅", "x₆", "x₇")
BASIS_LABELS = ("B₀", "B₁", "B₂", "B₃", "B₄", "B₅")
TITLE = "The basis walks in circles. The plan does not."
SUBTITLES = (
    "six bases describe the same point: x = 0, z = 0",
    "pivot 1: x₁ enters, x₅ leaves; theta = 0",
    "pivot 2: x₂ enters, x₆ leaves; theta = 0",
    "pivot 3: x₃ enters, x₁ leaves; theta = 0",
    "pivot 4: x₄ enters, x₂ leaves; theta = 0",
    "pivot 5: x₅ enters, x₃ leaves; theta = 0",
    "pivot 6 closes the same basis set; theta = 0",
    "Bland takes a different sixth pivot: x₁ enters instead of x₆. Still no move.",
    "Bland's seventh pivot finally moves the plan and raises z to 1.",
)
STAGE_DURATIONS = (18, 10, 10, 10, 10, 10, 18, 18, 30)
TOTAL_FRAMES = sum(STAGE_DURATIONS)
_ends = []
_total = 0
for _duration in STAGE_DURATIONS:
    _total += _duration
    _ends.append(_total - 1)
HOLD_INDICES = tuple(_ends)

CYCLE_RESULT = simplex(A, B, C, START_BASIS, rule="dantzig")
BLAND_RESULT = simplex(A, B, C, START_BASIS, rule="bland")
CYCLE = CYCLE_RESULT.cycle
BLAND_BRANCH = BLAND_RESULT.steps[5:7]
CYCLE_ARROW_LABELS = tuple(
    f"{VARIABLE_LABELS[step.pivot.entering]} in, "
    f"{VARIABLE_LABELS[step.pivot.leaving]} out"
    for step in CYCLE
)
BLAND_ARROW_LABELS = tuple(
    f"{VARIABLE_LABELS[step.pivot.entering]} in\n"
    f"{VARIABLE_LABELS[step.pivot.leaving]} out"
    for step in BLAND_BRANCH
)
CYCLE_BASES = tuple(step.basis for step in CYCLE)
BLAND_BASIS = BLAND_RESULT.steps[6].basis
FINAL_POINT = BLAND_RESULT.x[:4]
FINAL_VALUE = BLAND_RESULT.value

CENTER = (3.25, 3.45)
RADIUS = 2.0
_angles = (-60, -120, -180, -240, -300, -360)
NODE_POSITIONS = tuple(
    (CENTER[0] + RADIUS * math.cos(math.radians(angle)),
     CENTER[1] + RADIUS * math.sin(math.radians(angle)))
    for angle in _angles
)
BRANCH_NODE_POSITION = (7.15, NODE_POSITIONS[5][1])
FINAL_NODE_POSITION = (9.45, NODE_POSITIONS[5][1])
FINAL_NODE_RADIUS = 0.82


def _midpoint(start, end):
    return ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2)


CYCLE_ARROW_ANCHORS = tuple(
    _midpoint(NODE_POSITIONS[index],
              NODE_POSITIONS[(index + 1) % len(NODE_POSITIONS)])
    for index in range(len(NODE_POSITIONS))
)
BLAND_ARROW_ANCHORS = (
    _midpoint(NODE_POSITIONS[5], BRANCH_NODE_POSITION),
    _midpoint(BRANCH_NODE_POSITION, FINAL_NODE_POSITION),
)
_cycle_label_offsets = (
    (0, -24), (-9, -5), (-9, 7), (0, 23), (12, 9), (20, -9),
)


def frame_stage(index):
    index = max(0, min(index, TOTAL_FRAMES - 1))
    for stage, end in enumerate(HOLD_INDICES):
        if index <= end:
            return stage
    return len(HOLD_INDICES) - 1


def subtitle_for_frame(index):
    return SUBTITLES[frame_stage(index)]


def _arrow(ax, start, end, color, lw=1.4, rad=0, end_radius=0.49):
    points_per_unit = ax.get_window_extent().width / (ax.get_xlim()[1] - ax.get_xlim()[0]) * 72 / ax.figure.dpi
    ax.add_patch(FancyArrowPatch(
        start, end, arrowstyle="-|>", mutation_scale=11,
        connectionstyle=f"arc3,rad={rad}", color=color, linewidth=lw,
        shrinkA=0.49 * points_per_unit + 2, shrinkB=end_radius * points_per_unit + 2,
        zorder=3,
    ))


def _tag(ax, text, anchor, offset=(0, 0), color=TEXT_DIM, size=7.0):
    ax.annotate(
        text, xy=anchor, xytext=offset, textcoords="offset points",
        ha="center", va="center", color=color, fontsize=size,
        bbox=dict(boxstyle="square,pad=0.18", facecolor=SURFACE,
                  edgecolor=HAIRLINE, linewidth=0.45),
        zorder=8,
    )


def draw_basis(ax, point, label, basis, radius=0.49, color=TEXT_DIM, active=False):
    x, y = point
    ax.add_patch(Circle(
        point, radius, facecolor=PLAN_FILL if color == PLAN else SURFACE,
        edgecolor=color if active else HAIRLINE, linewidth=2.2 if active else 1, zorder=5,
    ))
    ax.text(x, y + 0.12, label, ha="center", va="center", color=color,
            fontsize=8.5, weight="semibold", zorder=6)
    ax.text(x, y - 0.12, ", ".join(VARIABLE_LABELS[j] for j in basis),
            ha="center", va="center", color=TEXT_DIM, fontsize=7.3, zorder=6)


def primal_state(stage):
    if stage <= 6:
        iteration = CYCLE[stage % len(CYCLE)]
        pivot = CYCLE[stage - 1].pivot if stage else None
    elif stage == 7:
        iteration, pivot = BLAND_BRANCH[1], BLAND_BRANCH[0].pivot
    else:
        iteration, pivot = BLAND_RESULT.steps[-1], BLAND_BRANCH[1].pivot
    return iteration, pivot


def draw_primal(ax, iteration, moved):
    style(ax, xlabel="x₁", ylabel="x₃")
    ax.set(xlim=(-0.2, 1.2), ylim=(-0.2, 1.2), xticks=(0, 1), yticks=(0, 1))
    ax.set_aspect("equal")
    ax.axhline(0, color=HAIRLINE, lw=0.8)
    ax.axvline(0, color=HAIRLINE, lw=0.8)
    point = iteration.x[0], iteration.x[2]
    if moved:
        ax.plot([0, point[0]], [0, point[1]], color=PLAN, lw=1.3, linestyle="--")
        ax.plot(0, 0, "o", mfc=SURFACE, mec=PLAN, mew=1.3, ms=6)
    ax.plot(*point, "o", color=PLAN, mec=SURFACE, mew=1.5, ms=10)


def draw_graph(ax, stage):
    ax.set(xlim=(0.15, 10.55), ylim=(0.32, 6.55))
    ax.set_aspect("equal", adjustable="box")
    ax.apply_aspect()
    ax.axis("off")
    ax.add_patch(Circle(
        CENTER, RADIUS, fill=False, edgecolor=HAIRLINE,
        linewidth=0.8, linestyle=(0, (2, 3)), zorder=1,
    ))

    for edge in range(min(stage, len(CYCLE))):
        start = NODE_POSITIONS[edge]
        end = NODE_POSITIONS[(edge + 1) % len(NODE_POSITIONS)]
        color = WARN if edge == stage - 1 or edge == len(CYCLE) - 1 else TEXT_DIM
        _arrow(ax, start, end, color, rad=0.08)
        _tag(ax, CYCLE_ARROW_LABELS[edge], CYCLE_ARROW_ANCHORS[edge],
             _cycle_label_offsets[edge], color=color, size=7.5)
    for i, point in enumerate(NODE_POSITIONS):
        active = stage <= 6 and i == stage % len(CYCLE)
        draw_basis(ax, point, BASIS_LABELS[i], CYCLE_BASES[i],
                   color=WARN if active else TEXT_DIM, active=active)

    if stage >= 7:
        color = WARN if stage == 7 else TEXT_DIM
        _arrow(ax, NODE_POSITIONS[5], BRANCH_NODE_POSITION, color, lw=1.9)
        _tag(ax, f"Bland: {BLAND_ARROW_LABELS[0]}",
             BLAND_ARROW_ANCHORS[0], (0, 19), color=color, size=7.2)
        draw_basis(ax, BRANCH_NODE_POSITION, "Bland 6", BLAND_BASIS,
                   color=color, active=stage == 7)
    if stage >= 8:
        _arrow(ax, BRANCH_NODE_POSITION, FINAL_NODE_POSITION, PLAN, lw=1.9,
               end_radius=FINAL_NODE_RADIUS)
        _tag(ax, BLAND_ARROW_LABELS[1], BLAND_ARROW_ANCHORS[1],
             (0, 19), color=PLAN, size=7.2)
        draw_basis(ax, FINAL_NODE_POSITION, "Bland 7", BLAND_RESULT.basis,
                   radius=FINAL_NODE_RADIUS, color=PLAN, active=True)


def cycle_gif():
    fig, ax = figure(13, 6.4)
    ax.set_position((0.04, 0.12, 0.64, 0.67))
    primal = fig.add_axes((0.74, 0.38, 0.20, 0.39))
    fig.text(0.06, 0.95, TITLE, fontsize=14, color=TEXT, weight="semibold")
    subtitle = fig.text(0.06, 0.89, "", fontsize=10, color=TEXT_DIM)
    fig.text(0.06, 0.80, "Basis graph", fontsize=11, color=TEXT, weight="semibold")
    fig.text(0.72, 0.80, "Same primal coordinates", fontsize=11, color=PLAN, weight="semibold")
    pivot_note = fig.text(0.06, 0.10, "", fontsize=11, color=TEXT)
    plan = fig.text(0.72, 0.27, "", fontsize=11, color=PLAN)
    value = fig.text(0.72, 0.22, "", fontsize=11, color=PLAN, weight="semibold")
    basic = fig.text(0.72, 0.13, "", fontsize=10, color=TEXT_DIM, linespacing=1.4)

    def update(index):
        stage = frame_stage(index)
        iteration, pivot = primal_state(stage)
        subtitle.set_text(SUBTITLES[stage])
        ax.clear()
        primal.clear()
        draw_graph(ax, stage)
        draw_primal(primal, iteration, moved=stage == 8)
        plan.set_text(f"x = ({', '.join(map(str, iteration.x[:4]))})")
        value.set_text(f"z = {iteration.value}" + (" · unchanged" if stage < 8 else " · improved"))
        basic.set_text("current basic values\n" + "   ".join(
            f"{VARIABLE_LABELS[j]}={iteration.x[j]}" for j in iteration.basis
        ))
        pivot_note.set_text("The basis names the basic variables." if pivot is None else
                            f"Step size = {pivot.theta}  ·  "
                            + ("labels change; the plan stays put" if not pivot.theta
                               else "this time the plan moves"))
        return []

    animate(fig, update, TOTAL_FRAMES, OUT / "cycle.gif", fps=12, hold=2.5,
            preserve_colors=(PLAN, WARN))


if __name__ == "__main__":
    cycle_gif()
