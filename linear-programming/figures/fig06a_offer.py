"""The mill's earnings and the buyer's fair bill meet on one scale."""

from fractions import Fraction

from illuminate.draw import (HAIRLINE, PLAN, PRICE, SURFACE, TEXT, TEXT_DIM,
                             WARN, animate, chapter_dir, figure)
from linprog import mill as f

if __package__:
    from .fig06b_sandwich import BEST_OFFER, fair_offer_corners, stock_checks
    from .scene import clip, draw_axes, draw_region, fill, line_where
else:
    from fig06b_sandwich import BEST_OFFER, fair_offer_corners, stock_checks
    from scene import clip, draw_axes, draw_region, fill, line_where

OUT = chapter_dir("06-buying-the-hours")
MILL = f.MILL
PRODUCT_ROWS = tuple(zip(*MILL.A))
FAIR_CORNERS = fair_offer_corners()
MIDDLE, HIGH = (offer for offer, _ in FAIR_CORNERS[1:])
UNFAIR = (Fraction(1), Fraction(1))
STAGES = ((0, 16), (18, 16), (18, 0), (18, 12), (26, 12), (0, 1))
FRAMES = sum(move + hold for move, hold in STAGES)
TRANSITIONS = (
    (UNFAIR, UNFAIR, f.ALL_FIVE, f.ALL_FIVE),
    (UNFAIR, MIDDLE, f.ALL_FIVE, f.ALL_FIVE),
    (MIDDLE, HIGH, f.ALL_FIVE, f.ALL_FIVE),
    (HIGH, MIDDLE, f.ALL_FIVE, f.ALL_FIVE),
    (MIDDLE, BEST_OFFER, f.ALL_FIVE, f.BEST),
    (BEST_OFFER, BEST_OFFER, f.BEST, f.BEST),
)
CAPTIONS = (
    "An offer is fair only if it covers the value of each product.",
    "Raise the offer until both products are covered.",
    "Every fair offer puts a ceiling on what the mill can earn.",
    "Lower the fair bill; then improve the plan to meet it.",
    "The plan earns more as the fair bill falls.",
    "Both walls are tight, and both products are priced at their value.",
)


def frame_state(index):
    offset = min(index, FRAMES - 1)
    for stage, (move, hold) in enumerate(STAGES):
        if offset < move + hold:
            t = Fraction(min(offset, move), move) if move else Fraction(1)
            t = t * t * (3 - 2 * t)
            a, b, x, y = TRANSITIONS[stage]
            return stage, mix(a, b, t), mix(x, y, t)
        offset -= move + hold


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def cost(x, y):
    return sum(a * b for a, b in zip(x, y))


def decimal(value):
    return str(value) if value.denominator == 1 else f"{float(value):.1f}"


def pair(values):
    return "(" + ", ".join(map(decimal, values)) + ")"


def dot(ax, point, color):
    ax.plot(*map(float, point), "o", color=color, markersize=8,
            markeredgecolor=SURFACE, markeredgewidth=1.4, zorder=8)


def draw_offer(ax, offer, bill, fair, stage):
    ax.set(xlim=(-0.18, 5.5), ylim=(-0.18, 5.5), xticks=range(6), yticks=range(6),
           xlabel="lathe price", ylabel="press price")
    ax.set_aspect("equal")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.grid(color=HAIRLINE, ls=":", lw=0.7)
    ax.set_axisbelow(True)
    region = [(0, 0), (5.5, 0), (5.5, 5.5), (0, 5.5)]
    for row, value in zip(PRODUCT_ROWS, MILL.c):
        region = clip(region, row, value, keep_le=False)
    fill(ax, region, PRICE, 0.12)
    x = 0.4
    for row, value, label in zip(PRODUCT_ROWS, MILL.c, f.PRODUCTS):
        ax.plot([0, float(value / row[0])], [float(value / row[1]), 0],
                color=PRICE, lw=1.6, zorder=3)
        ax.annotate(label, (x, (value - row[0] * x) / float(row[1])),
                    xytext=(0, 5), textcoords="offset points", color=PRICE,
                    fontsize=9, zorder=7,
                    bbox=dict(facecolor=SURFACE, edgecolor="none", pad=1))
    ax.text(4.1, 4.6, "fair offers", color=PRICE, fontsize=9, ha="center")
    if stage >= 2:
        for point, _ in FAIR_CORNERS:
            ax.plot(*map(float, point), "o", color=PRICE, alpha=0.45, ms=4,
                    clip_on=False, zorder=5)
        line_where(ax, MILL.b, float(bill), color=PRICE, linestyle="--", linewidth=1)
    dot(ax, offer, PRICE if fair else WARN)
    ax.set_title(f"buyer's offer {pair(offer)}", color=PRICE, fontsize=11, pad=10)


def draw_plan(ax, plan, meeting):
    draw_axes(ax)
    ax.set(xlim=(-0.5, 23), ylim=(-0.5, 18.5))
    draw_region(ax)
    for label, row, stock, x in zip(f.RESOURCES, MILL.A, MILL.b, (5, 17)):
        color = PLAN if meeting else TEXT_DIM
        line_where(ax, row, float(stock), color=color, linewidth=2 if meeting else 1)
        y = float((stock - row[0] * x) / row[1])
        ax.annotate(label, (x, y), xytext=(0, -5), textcoords="offset points",
                    ha="right", va="top", color=color, fontsize=9,
                    bbox=dict(facecolor=SURFACE, edgecolor="none", pad=1))
    dot(ax, plan, PLAN)
    ax.set_title(f"mill plan {pair(plan)}", color=PLAN, fontsize=11, pad=10)


def draw_gap(ax, value, bill, fair):
    ax.set(xlim=(74, 106), ylim=(-0.45, 1), yticks=[],
           xticks=range(75, 106, 5), xlabel="thousand roubles")
    for side in ("left", "top", "right"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_position(("data", 0))
    ax.xaxis.set_label_coords(0.5, 0.02)
    if fair:
        midpoint = float((value + bill) / 2)
        if value != bill:
            gap = bill - value
            amount = "<0.1" if gap < Fraction(1, 10) else decimal(gap)
            ax.hlines(0.45, float(value), float(bill), color=TEXT_DIM, lw=1.5)
            ax.vlines([float(value), float(bill)], 0.35, 0.55, color=TEXT_DIM, lw=1)
            ax.text(midpoint, 0.66, f"{amount} apart", ha="center",
                    va="bottom", fontsize=10, color=TEXT)
        else:
            ax.text(midpoint, 0.68, f"meet at {f.money(bill)}", ha="center",
                    va="bottom", fontsize=11, color=TEXT, fontweight="semibold")
        ax.annotate(f"bill {decimal(bill)}", (float(bill), 0), xytext=(6, 7),
                    textcoords="offset points", color=PRICE, ha="left", fontsize=10)
        dot(ax, (bill, 0), PRICE)
    else:
        ax.text(0.98, 0.8, "unfair offers do not give a ceiling", color=WARN,
                transform=ax.transAxes, ha="right", fontsize=10)
    ax.annotate(f"plan {decimal(value)}", (float(value), 0), xytext=(-6, 7),
                textcoords="offset points", color=PLAN, ha="right", fontsize=10)
    if fair and bill == value:
        ax.plot(float(value), 0, marker="o", markersize=8, mfc=PLAN, mfcalt=PRICE,
                fillstyle="left", mec=SURFACE, mew=1, zorder=9)
    else:
        dot(ax, (value, 0), PLAN)


def offer_gif():
    fig, offer_ax = figure(10.8, 7.0)
    offer_ax.set_position([0.10, 0.40, 0.34, 0.43])
    plan_ax = fig.add_axes([0.56, 0.40, 0.36, 0.43])
    gap_ax = fig.add_axes([0.10, 0.15, 0.82, 0.15])
    fig.text(0.10, 0.955, "A fair bill is a ceiling. The best plan touches it.",
             fontsize=14, weight="semibold", color=TEXT)
    caption = fig.text(0.10, 0.907, "", fontsize=11, color=TEXT_DIM)
    left = fig.text(0.10, 0.072, "", fontsize=10, color=PRICE, va="top")
    right = fig.text(0.56, 0.072, "", fontsize=10, color=PLAN, va="top")

    def update(i):
        stage, offer, plan = frame_state(i)
        value, bill = MILL.value(plan), cost(MILL.b, offer)
        product_costs = tuple(cost(row, offer) for row in PRODUCT_ROWS)
        fair = all(p >= c for p, c in zip(product_costs, MILL.c))
        meeting = stage == len(STAGES) - 1
        for ax in (offer_ax, plan_ax, gap_ax):
            ax.clear()
        draw_offer(offer_ax, offer, bill, fair, stage)
        draw_plan(plan_ax, plan, meeting)
        draw_gap(gap_ax, value, bill, fair)
        caption.set_text(CAPTIONS[stage])
        left.set_color(PRICE if fair else WARN)
        left.set_text("\n".join(
            f"{name}: hours cost {decimal(p)}, product value {c}"
            for name, p, c in zip(f.PRODUCTS, product_costs, MILL.c)
        ))
        right.set_text("\n".join(
            f"{resource}: {decimal(used)} of {stock} hours"
            + (f" × {price} = {stock * price}" if meeting else "")
            for resource, (used, stock, price) in zip(f.RESOURCES, stock_checks(plan, offer))
        ))
        return []

    animate(fig, update, FRAMES, OUT / "offer.gif", fps=12, hold=3.0,
            preserve_colors=(PLAN, PRICE, WARN))


if __name__ == "__main__":
    offer_gif()
