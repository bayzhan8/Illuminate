"""Prices grow until the tight assignment graph has a perfect matching."""

from fractions import Fraction as Q

from matplotlib.patches import Circle, Rectangle

from illuminate.draw import (HAIRLINE, PLAN, PLAN_FILL, PRICE, SURFACE, TEXT,
                             TEXT_DIM, WARN, animate, chapter_dir, figure)
from linprog.primal_dual import hungarian

OUT = chapter_dir("19-primal-dual")
ORDERS = ("birch", "pine", "alder")
COSTS = (
    (Q(4), Q(2), Q(5)),
    (Q(3), Q(6), Q(4)),
    (Q(5), Q(4), Q(7)),
)
RESULT = hungarian(COSTS)
ROUND_BOUNDS = tuple(round_.bound for round_ in RESULT.rounds)
ASSIGNMENT_CELLS = tuple(sorted(RESULT.assignment.items()))

TITLE = "When the slack hits zero, the edge appears"
HOLD_FRAMES = 18
MOVE_FRAMES = 18
TOTAL_FRAMES = (
    len(RESULT.rounds) * HOLD_FRAMES
    + (len(RESULT.rounds) - 1) * MOVE_FRAMES
)
HOLD_INDICES = tuple(
    HOLD_FRAMES + index * (HOLD_FRAMES + MOVE_FRAMES) - 1
    for index in range(len(RESULT.rounds))
)


def fraction_text(value):
    value = Q(value)
    sign = "−" if value < 0 else ""
    numerator = abs(value.numerator)
    if value.denominator == 1:
        return f"{sign}{numerator}"
    return f"{sign}{numerator}/{value.denominator}"


def _move_subtitle(round_):
    rows = ", ".join(f"u{row + 1}" for row in round_.S)
    columns = ", ".join(f"v_{ORDERS[column]}" for column in round_.N)
    return (
        f"raise {rows}; lower {columns} by theta = "
        f"{fraction_text(round_.theta)}"
    )


ROUND_SUBTITLES = tuple(
    (
        f"round {index}: {len(round_.S)} lathes, "
        f"{len(round_.N)} order"
        f"{'' if len(round_.N) == 1 else 's'}; "
        f"theta = {fraction_text(round_.theta)} at lathe "
        f"{round_.theta_pair[0] + 1}–{ORDERS[round_.theta_pair[1]]}"
        if round_.theta_pair is not None
        else f"round {index}: the tight pairs make a full assignment"
    )
    for index, round_ in enumerate(RESULT.rounds)
)
MOVE_SUBTITLES = tuple(
    _move_subtitle(round_) for round_ in RESULT.rounds[:-1]
)
BOUND_TEXT = "bound Σu + Σv = " + " → ".join(
    fraction_text(value) for value in ROUND_BOUNDS
)


def frame_state(index):
    index = max(0, min(index, TOTAL_FRAMES - 1))
    for round_index in range(len(RESULT.rounds)):
        if index < HOLD_FRAMES:
            return round_index, False, Q(0)
        index -= HOLD_FRAMES
        if round_index < len(RESULT.rounds) - 1:
            if index < MOVE_FRAMES:
                return round_index, True, Q(index, MOVE_FRAMES - 1)
            index -= MOVE_FRAMES
    return len(RESULT.rounds) - 1, False, Q(0)


def subtitle_for_frame(index):
    round_index, moving, progress = frame_state(index)
    if moving and progress < 1:
        return MOVE_SUBTITLES[round_index]
    return ROUND_SUBTITLES[round_index + int(moving)]


def _display_prices(round_index, moving, progress):
    start = RESULT.rounds[round_index]
    if not moving:
        return start.u, start.v
    end = RESULT.rounds[round_index + 1]
    u = tuple(
        left + progress * (right - left)
        for left, right in zip(start.u, end.u)
    )
    v = tuple(
        left + progress * (right - left)
        for left, right in zip(start.v, end.v)
    )
    return u, v


def assignment_frame(index):
    round_index, moving, progress = frame_state(index)
    u, v = _display_prices(round_index, moving, progress)
    slacks = tuple(tuple(cost - u[i] - v[j] for j, cost in enumerate(row))
                   for i, row in enumerate(COSTS))
    settled = RESULT.rounds[round_index + int(moving and progress == 1)]
    return u, v, slacks, settled


def tight_edges(slacks):
    return {(i, j) for i, row in enumerate(slacks) for j, value in enumerate(row) if value == 0}


def _draw_matrix(ax, u, v, slacks, tight, matching, obstruction):
    ax.clear()
    ax.set(xlim=(-1.4, 3.05), ylim=(-0.1, 3.9), aspect="equal")
    ax.axis("off")
    for j, order in enumerate(ORDERS):
        ax.text(j + 0.5, 3.24, order, color=TEXT_DIM, fontsize=9, ha="center")
        ax.text(j + 0.5, 3.57, f"v{j + 1}={fraction_text(v[j])}",
                color=PRICE, fontsize=9, ha="center")

    for i, row in enumerate(slacks):
        y = len(slacks) - 1 - i
        ax.text(-0.17, y + 0.61, f"lathe {i + 1}", color=TEXT_DIM, fontsize=9,
                ha="right", va="center")
        ax.text(-0.17, y + 0.35, f"u{i + 1}={fraction_text(u[i])}",
                color=PRICE, fontsize=9, ha="right", va="center")
        for j, slack in enumerate(row):
            cell = (i, j)
            ready = cell in tight
            selected = cell in matching
            ax.add_patch(Rectangle(
                (j, y), 1, 1, facecolor=PLAN_FILL if selected else SURFACE,
                edgecolor=PLAN if ready else HAIRLINE,
                linewidth=1.7 if ready else 0.8, zorder=2 if ready else 1,
            ))
            ax.text(j + 0.5, y + 0.5, fraction_text(slack), fontsize=11,
                    color=PLAN if ready else TEXT, ha="center", va="center",
                    weight="semibold" if ready else "normal", zorder=3)
            if cell == obstruction:
                ax.add_patch(Circle((j + 0.5, y + 0.5), radius=0.34, fill=False,
                                    edgecolor=WARN, linewidth=1.4, zorder=4))


def _draw_graph(ax, tight, matching, round_):
    ax.clear()
    ax.set(xlim=(-0.85, 4.0), ylim=(-0.35, 2.62))
    ax.axis("off")
    left, right = 0, 3
    for i, j in sorted(tight, key=lambda cell: (cell in matching, cell)):
        selected = (i, j) in matching
        ax.plot((left, right), (2 - i, 2 - j), color=PLAN,
                lw=3.1 if selected else 1.3, alpha=1 if selected else 0.58,
                zorder=2 if selected else 1)

    for i, order in enumerate(ORDERS):
        y = 2 - i
        for x, blocked in ((left, i in round_.S), (right, i in round_.N)):
            ax.plot(x, y, "o", mfc=SURFACE, mec=WARN if blocked else PLAN,
                    mew=1.7, ms=8, zorder=3)
        ax.annotate(f"lathe {i + 1}", (left, y), xytext=(-9, 0),
                    textcoords="offset points", ha="right", va="center", fontsize=9)
        ax.annotate(order, (right, y), xytext=(9, 0), textcoords="offset points",
                    ha="left", va="center", fontsize=9)


def hungarian_gif():
    fig, matrix = figure(12, 6.0)
    matrix.set_position((0.06, 0.19, 0.43, 0.59))
    graph = fig.add_axes((0.54, 0.22, 0.41, 0.52))
    fig.text(0.07, 0.94, TITLE,
             fontsize=14, color=TEXT, weight="semibold")
    subtitle = fig.text(0.07, 0.88, "", fontsize=10, color=TEXT_DIM)
    fig.text(0.07, 0.79, "Slack: cost − row price − order price", fontsize=10, color=TEXT)
    fig.text(0.54, 0.79, "Tight assignment graph", fontsize=10, color=TEXT)
    fig.text(0.54, 0.19, "Blue edges: zero slack  ·  thick: matched", fontsize=9, color=PLAN)
    bound = fig.text(0.07, 0.09, "", fontsize=10, color=PRICE)
    status = fig.text(0.54, 0.09, "", fontsize=10, weight="semibold")

    def update(index):
        u, v, slacks, round_ = assignment_frame(index)
        tight = tight_edges(slacks)
        matching = set(round_.matching)
        _draw_matrix(matrix, u, v, slacks, tight, matching, round_.theta_pair)
        _draw_graph(graph, tight, matching, round_)
        subtitle.set_text(subtitle_for_frame(index))
        current_bound = fraction_text(sum(u) + sum(v))
        bound.set_text(f"Dual bound = {current_bound}")
        if len(matching) == len(COSTS):
            status.set_color(PLAN)
            status.set_text(f"Optimal: cost {fraction_text(RESULT.cost)} = bound {current_bound}")
        else:
            n, m = len(round_.S), len(round_.N)
            status.set_color(WARN)
            status.set_text(f"Obstruction: {n} lathes, {m} {'order' if m == 1 else 'orders'}")
        return []

    animate(fig, update, TOTAL_FRAMES, OUT / "hungarian.gif",
            fps=12, hold=3.0, preserve_colors=(PLAN, PRICE, WARN))


if __name__ == "__main__":
    hungarian_gif()
