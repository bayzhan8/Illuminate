"""Move through the optimal price face to a strictly complementary pair."""

from fractions import Fraction as Q

from illuminate.draw import (HAIRLINE, PLAN, PRICE, PRICE_FILL, SURFACE, TEXT,
                             TEXT_DIM, WARN, animate, chapter_dir, figure,
                             style)
from linprog.lp import LP
from linprog.strict import strict_pair

if __package__:
    from .scene import draw_region, mark
else:
    from scene import draw_region, mark

OUT = chapter_dir("20-strict")
RESOURCES = ("lathe", "press", "glue")
A = (
    (Q(1), Q(2)),
    (Q(1), Q(1)),
    (Q(2), Q(3)),
)
B = (Q(32), Q(20), Q(52))
C = (Q(3), Q(5))
RESULT = strict_pair(A, B, C)
PRIMAL = LP.build(C, A, B)
PRIMAL_SLACKS = tuple(stock - sum(a * x for a, x in zip(row, RESULT.x))
                      for row, stock in zip(A, B))
WALL_STYLES = ("-", (0, (5, 3)), (0, (1, 2)))
START_PRICES = RESULT.price_witnesses[0]
END_PRICES = RESULT.price_witnesses[2]
MIDDLE_PRICES = tuple(
    (left + right) / 2
    for left, right in zip(START_PRICES, END_PRICES)
)
PARAMETERS = (
    START_PRICES[2], MIDDLE_PRICES[2], END_PRICES[2]
)
BILL = sum(
    (bound * price for bound, price in zip(B, MIDDLE_PRICES)), Q(0)
)

TITLE = "The strictest kind of fit"
HOLD_FRAMES = 18
MOVE_FRAMES = 18
TOTAL_FRAMES = 3 * HOLD_FRAMES + 2 * MOVE_FRAMES
HOLD_INDICES = (
    HOLD_FRAMES - 1,
    2 * HOLD_FRAMES + MOVE_FRAMES - 1,
    TOTAL_FRAMES - 1,
)


def fraction_text(value):
    value = Q(value)
    sign = "−" if value < 0 else ""
    numerator = abs(value.numerator)
    if value.denominator == 1:
        return f"{sign}{numerator}"
    return f"{sign}{numerator}/{value.denominator}"


def prices_at(parameter):
    parameter = Q(parameter)
    span = PARAMETERS[2] - PARAMETERS[0]
    progress = (parameter - PARAMETERS[0]) / span
    return tuple(
        left + progress * (right - left)
        for left, right in zip(START_PRICES, END_PRICES)
    )


def frame_state(index):
    index = max(0, min(index, TOTAL_FRAMES - 1))
    for stage in range(3):
        if index < HOLD_FRAMES:
            return stage, False, Q(0)
        index -= HOLD_FRAMES
        if stage < 2:
            if index < MOVE_FRAMES:
                return stage, True, Q(index, MOVE_FRAMES - 1)
            index -= MOVE_FRAMES
    return 2, False, Q(0)


def frame_parameter(index):
    stage, moving, progress = frame_state(index)
    if not moving:
        return PARAMETERS[stage]
    start, end = PARAMETERS[stage:stage + 2]
    return start + progress * (end - start)


def subtitle_for_frame(index):
    stage, moving, _ = frame_state(index)
    parameter = frame_parameter(index)
    if moving:
        return (
            f"prices slide along the optimal face; bill remains "
            f"{fraction_text(BILL)}"
        )
    if stage == 1:
        return (
            f"s = {fraction_text(parameter)}; strict: every tight row "
            "has a positive price"
        )
    return (
        f"s = {fraction_text(parameter)}; "
        "tight but priced 0: not strict"
    )


def positive_price_rows(prices):
    return {i for i, price in enumerate(prices) if price > 0}


def _draw_segment(ax, parameter):
    ax.clear()
    start, middle, end = PARAMETERS
    ax.set(xlim=(-0.06, 1.06), ylim=(-0.55, 0.45))
    ax.axis("off")
    ax.plot((start, end), (0, 0), color=PRICE, lw=1.5)
    ax.plot((start, end), (0, 0), "o", mfc=SURFACE, mec=PRICE, mew=1.4, ms=6)
    ax.plot(parameter, 0, "o", mfc=PRICE, mec=SURFACE, mew=1, ms=8, zorder=5)
    for value in PARAMETERS:
        ax.text(value, -0.31, fraction_text(value), color=PRICE, fontsize=9, ha="center")
    ax.text(middle, 0.30, "s on the optimal price segment", ha="center",
            color=TEXT_DIM, fontsize=9)


def _draw_primal(ax):
    style(ax, xlabel="3-ply batches t", ylabel="5-ply batches f")
    ax.set(xlim=(-0.8, 21), ylim=(-0.8, 21), xticks=range(0, 21, 4),
           yticks=range(0, 21, 4), aspect="equal")
    draw_region(ax, PRIMAL)
    end_t = (0, 21)
    for i, ((a, b), stock, label) in enumerate(zip(A, B, RESOURCES)):
        end_f = tuple((stock - a * t) / b for t in end_t)
        ax.plot(end_t, end_f, color=PLAN, lw=1.7, ls=WALL_STYLES[i], zorder=4)
        t, offset, ha = ((2, (-5, -20), "left"),
                         (17, (0, -18), "center"),
                         (15, (18, 18), "left"))[i]
        ax.annotate(label, (t, (stock - a * t) / b), xytext=offset,
                    textcoords="offset points", fontsize=9, color=PLAN, ha=ha,
                    bbox=dict(facecolor=SURFACE, edgecolor="none", pad=1),
                    arrowprops=dict(arrowstyle="-", lw=0.7, color=PLAN), zorder=7)
    mark(ax, RESULT.x, size=9)


def _draw_bars(ax, prices):
    ax.clear()
    ax.set(xlim=(-2.75, 2.72), ylim=(-0.5, 2.5))
    ax.set_yticks([])
    ax.set_xticks((0, 1, 2))
    ax.tick_params(axis="x", length=0, pad=6, colors=TEXT_DIM, labelsize=9)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_bounds(0, 2)
    ax.spines["bottom"].set_color(HAIRLINE)
    for tick in (0, 1, 2):
        ax.axvline(tick, color=HAIRLINE, lw=0.6, zorder=1)

    for i, (resource, slack, price) in enumerate(zip(RESOURCES, PRIMAL_SLACKS, prices)):
        y = len(RESOURCES) - 1 - i
        ax.plot((-2.61, -2.28), (y, y), ls=WALL_STYLES[i],
                color=PLAN, lw=1.5)
        ax.text(-2.18, y, resource, color=PLAN, fontsize=10, va="center")
        ax.text(-0.16, y, f"slack {fraction_text(slack)}", color=PLAN,
                fontsize=9, ha="right", va="center")
        if price:
            ax.barh(y, float(price), height=0.45, color=PRICE_FILL,
                    edgecolor=PRICE, linewidth=1.5, zorder=3)
        else:
            ax.plot(0, y, "o", mfc=SURFACE, mec=WARN, mew=1.5, ms=6, zorder=4)
        ax.text(float(price) + 0.10, y, fraction_text(price), fontsize=10,
                color=PRICE if price else WARN, va="center", zorder=5)


def strict_gif():
    fig, primal = figure(12, 6.2)
    primal.set_position((0.075, 0.27, 0.38, 0.50))
    bars = fig.add_axes((0.49, 0.40, 0.46, 0.36))
    segment = fig.add_axes((0.61, 0.12, 0.28, 0.13))
    fig.text(0.07, 0.94, TITLE, fontsize=14, color=TEXT, weight="semibold")
    subtitle = fig.text(0.07, 0.88, "", fontsize=10, color=TEXT_DIM)
    fig.text(0.07, 0.79, "Fixed primal plan", fontsize=11, color=PLAN, weight="semibold")
    fig.text(0.49, 0.79, "Same resources, changing dual prices", fontsize=11,
             color=PRICE, weight="semibold")
    plan = ", ".join(map(fraction_text, RESULT.x))
    fig.text(0.07, 0.14, f"Plan ({plan}): all three walls are tight.",
             fontsize=10, color=PLAN)
    status = fig.text(0.49, 0.30, "", fontsize=10, weight="semibold")
    bill = fig.text(0.49, 0.063, "", fontsize=10, color=PRICE)
    _draw_primal(primal)

    def update(index):
        parameter = frame_parameter(index)
        prices = prices_at(parameter)
        subtitle.set_text(subtitle_for_frame(index))
        _draw_segment(segment, parameter)
        _draw_bars(bars, prices)
        priced = positive_price_rows(prices)
        missing = tuple(RESOURCES[i] for i, slack in enumerate(PRIMAL_SLACKS)
                        if slack == 0 and i not in priced)
        status.set_text(f"{', '.join(missing).capitalize()} tight, price zero: not strict."
                        if missing else "Strict: every tight row has a positive price.")
        status.set_color(WARN if missing else PLAN)
        current_bill = sum(bound * price for bound, price in zip(B, prices))
        bill.set_text(f"Bill = {fraction_text(current_bill)}  ·  s = {fraction_text(parameter)}")
        return []

    animate(fig, update, TOTAL_FRAMES, OUT / "strict.gif", fps=12, hold=3.0,
            preserve_colors=(PLAN, PRICE, WARN))


if __name__ == "__main__":
    strict_gif()
