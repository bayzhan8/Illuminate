"""Corner-plan values lie below all fair-offer bills."""

from fractions import Fraction
from itertools import combinations

from illuminate.draw import (HAIRLINE, PLAN, PRICE, SURFACE, TEXT, TEXT_DIM,
                             chapter_dir, figure, save)
from linprog import mill as f
from linprog.lp import dual_by_enumeration, solve_square

if __package__:
    from .scene import claim
else:
    from scene import claim

OUT = chapter_dir("06-buying-the-hours")
BEST_OFFER, BEST_BILL = dual_by_enumeration(f.MILL)


def stock_checks(plan, offer):
    for row, stock, price in zip(f.MILL.A, f.MILL.b, offer):
        used = sum(a * x for a, x in zip(row, plan))
        yield used, stock, price


def fair_offer_corners():
    boundaries = [
        (tuple(f.MILL.A[i][j] for i in range(f.MILL.m)), f.MILL.c[j])
        for j in range(f.MILL.n)
    ]
    boundaries.extend(
        (tuple(Fraction(int(i == j)) for i in range(f.MILL.m)), Fraction(0))
        for j in range(f.MILL.m)
    )
    found = {}
    for first, second in combinations(boundaries, f.MILL.m):
        offer = solve_square((first[0], second[0]), (first[1], second[1]))
        if offer is None or any(price < 0 for price in offer):
            continue
        if any(sum((offer[i] * f.MILL.A[i][j] for i in range(f.MILL.m)),
                   Fraction(0)) < f.MILL.c[j]
               for j in range(f.MILL.n)):
            continue
        bill = sum((offer[i] * f.MILL.b[i] for i in range(f.MILL.m)),
                   Fraction(0))
        found[offer] = bill
    return tuple(sorted(found.items(), key=lambda item: (item[1], item[0])))


def sandwich_still():
    fig, ax = figure(11.6, 6.0)
    fig.subplots_adjust(left=0.065, right=0.935, top=0.78, bottom=0.33)
    ax.set_xlim(-5, 110)
    ax.set_ylim(-2.6, 2.6)
    ax.set_yticks([])
    ax.set_xticks(range(0, 111, 10))
    ax.set_xlabel("thousand roubles", fontsize=10, color=TEXT_DIM, labelpad=4)
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)
    ax.grid(axis="x", color=HAIRLINE, linewidth=0.65,
            linestyle=(0, (1, 3)), zorder=0)
    ax.set_axisbelow(True)
    ax.axhline(0, color=TEXT, lw=1.25, zorder=2)

    plans = sorted(((f.MILL.value(point), point) for point in f.CORNERS),
                   key=lambda item: item[0])
    offers = list(fair_offer_corners())
    extra = (Fraction(2), Fraction(2))
    assert all(sum((extra[i] * f.MILL.A[i][j] for i in range(f.MILL.m)),
                   Fraction(0)) >= f.MILL.c[j]
               for j in range(f.MILL.n))
    extra_bill = sum((extra[i] * f.MILL.b[i] for i in range(f.MILL.m)),
                     Fraction(0))
    offers.append((extra, extra_bill))
    offers.sort(key=lambda item: item[1])

    plan_rows = (("0", -0.72), ("1", -0.72), ("2", -1.25), ("3", -1.8))
    for (value, point), (_, label_y) in zip(plans, plan_rows):
        x = float(value)
        ax.vlines(x, -0.08, -0.33, color=PLAN, lw=1.6, zorder=3)
        ax.plot([x], [-0.33], "o", color=PLAN, markersize=6.5, zorder=4)
        label = f"{value}: ({point[0]}, {point[1]})"
        ax.plot([x, x], [-0.38, label_y + 0.08], color=PLAN, lw=0.8, alpha=0.65,
                zorder=2)
        ax.text(x, label_y, label, color=PLAN, fontsize=8.5, ha="center",
                va="top", zorder=5,
                bbox=dict(boxstyle="square,pad=0.12", facecolor=SURFACE,
                          edgecolor="none"))

    offer_levels = (0.72, 1.22, 1.72, 2.22)
    for (offer, bill), label_y in zip(offers, offer_levels):
        x = float(bill)
        ax.vlines(x, 0.08, 0.33, color=PRICE, lw=1.6, zorder=3)
        ax.plot([x], [0.33], "o", color=PRICE, markersize=6.5, zorder=4)
        ax.plot([x, x], [0.38, label_y - 0.08], color=PRICE, lw=0.8, alpha=0.65,
                zorder=2)
        ax.text(x, label_y, f"{bill}: offer ({offer[0]}, {offer[1]})",
                color=PRICE, fontsize=8.5, ha="center", va="bottom", zorder=5,
                bbox=dict(boxstyle="square,pad=0.12", facecolor=SURFACE,
                          edgecolor="none"))

    ax.scatter([float(BEST_BILL)], [0], color=SURFACE, edgecolor=TEXT,
               s=64, linewidth=1.4, zorder=6)
    ax.annotate(f"{f.money(BEST_BILL)}\nplan = bill",
                (float(BEST_BILL), 0), xytext=(-72, 39),
                textcoords="offset points", ha="right", va="center",
                color=TEXT, fontsize=10, fontweight="semibold",
                arrowprops=dict(arrowstyle="-", color=TEXT, shrinkA=4, shrinkB=6))
    claim(ax, "every corner plan value is at most every fair bill",
          "plans below in blue · fair offers above in rust")

    for x, resource, (used, stock, price) in zip(
        (0.30, 0.70), f.RESOURCES, stock_checks(f.BEST, BEST_OFFER)
    ):
        fig.text(x, 0.165, f"{resource}: {used} of {stock} hours used",
                 color=PLAN, fontsize=11, ha="center")
        fig.text(x, 0.12, f"{price} thousand per hour × {stock} = {price * stock}",
                 color=PRICE, fontsize=10, ha="center")
    fig.text(0.5, 0.052, "both walls are tight: the bill buys no idle hours",
             color=TEXT_DIM, fontsize=10, ha="center")
    return save(fig, OUT / "sandwich.png", tight=False)


if __name__ == "__main__":
    sandwich_still()
