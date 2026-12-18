"""Build the linear-programming topic from lesson.md.

    python build.py chapters | page | sandbox | all

The structure lives in `illuminate.site`; this file names the chapters and
holds the sandboxes' JavaScript.
"""

from __future__ import annotations

import sys
from pathlib import Path

from illuminate.site import (Chapter, Sandbox, Topic, chapter_markdown,  # noqa: F401
                             main, slider, split_lesson)

ROOT = Path(__file__).resolve().parent

# The guide is six chapters of numbered sections, after a chapter 0 of its own.
# Each section keeps the folder it had when the chapters were numbered 0-28,
# and answers to that old #chN link as well as to its new anchor.
CHAPTERS = [
    Chapter(0, "00-what-this-is", "A week at the factory"),
    Chapter(1, "01-a-plan-is-a-point", "A plan is a point", label="1.1", anchor_id="s1-1", aliases=("ch1",), part="Chapter 1 · The picture"),
    Chapter(2, "02-a-limit-is-an-inequality", "A limit is an inequality", label="1.2", anchor_id="s1-2", aliases=("ch2",)),
    Chapter(3, "03-every-limit-at-once", "Every limit at once", label="1.3", anchor_id="s1-3", aliases=("ch3",)),
    Chapter(4, "04-value-has-a-direction", "Value has a direction", label="1.4", anchor_id="s1-4", aliases=("ch4",)),
    Chapter(5, "05-the-dot-product", "The dot product", label="1.5", anchor_id="s1-5", aliases=("ch5",)),
    Chapter(6, "06-one-shadow-one-line", "A line at right angles to its arrow", label="1.6", anchor_id="s1-6", aliases=("ch6",)),
    Chapter(7, "07-how-far-from-a-limit", "How far from a limit", label="1.7", anchor_id="s1-7", aliases=("ch7",)),
    Chapter(8, "08-is-there-a-best-plan", "Is there always a best plan?", label="1.8", anchor_id="s1-8", aliases=("ch8",)),
    Chapter(9, "09-best-is-a-corner", "Why the best plan is a corner", label="1.9", anchor_id="s1-9", aliases=("ch9",)),
    Chapter(10, "10-two-prices", "Two prices that prove it", label="1.10", anchor_id="s1-10", aliases=("ch10",)),
    Chapter(11, "11-writing-it-down", "Writing a problem down", label="2.1", anchor_id="s2-1", aliases=("ch11",), part="Chapter 2 · Modeling"),
    Chapter(12, "12-more-rows", "More rows from words", label="2.2", anchor_id="s2-2", aliases=("ch12",)),
    Chapter(13, "13-yes-or-no", "Yes-or-no decisions", label="2.3", anchor_id="s2-3", aliases=("ch13",)),
    Chapter(14, "14-buying-the-hours", "Someone buying the hours", label="3.1", anchor_id="s3-1", aliases=("ch14",), part="Chapter 3 · Duality"),
    Chapter(15, "15-one-more", "What one more hour is worth", label="3.2", anchor_id="s3-2", aliases=("ch15",)),
    Chapter(16, "lagrangian", "Prices as penalties", label="3.3", anchor_id="s3-3"),
    Chapter(17, "16-separation", "A line between a point and a shape", label="4.1", anchor_id="s4-1", aliases=("ch16",), part="Chapter 4 · Polyhedra"),
    Chapter(18, "17-shadows", "Eliminating a variable", label="4.2", anchor_id="s4-2", aliases=("ch17",)),
    Chapter(19, "18-plan-or-proof", "Either a plan or a proof", label="4.3", anchor_id="s4-3", aliases=("ch18",)),
    Chapter(20, "19-corners-by-algebra", "Corners by algebra", label="4.4", anchor_id="s4-4", aliases=("ch19",)),
    Chapter(21, "20-degeneracy", "Too many limits at one corner", label="4.5", anchor_id="s4-5", aliases=("ch20",)),
    Chapter(22, "21-corners-and-escape", "Corners and escape routes", label="4.6", anchor_id="s4-6", aliases=("ch21",)),
    Chapter(23, "28-strict", "The prices always exist", label="4.7", anchor_id="s4-7", aliases=("ch28",)),
    Chapter(24, "22-simplex", "Walking from corner to corner", label="5.1", anchor_id="s5-1", aliases=("ch22",), part="Chapter 5 · Simplex"),
    Chapter(25, "23-cycling", "Walking in circles, and the rule that stops it", label="5.2", anchor_id="s5-2", aliases=("ch23",)),
    Chapter(26, "24-dual-simplex", "Repairing a plan from the price side", label="5.3", anchor_id="s5-3", aliases=("ch24",)),
    Chapter(27, "25-sensitivity", "How far the answer holds", label="5.4", anchor_id="s5-4", aliases=("ch25",)),
    Chapter(28, "26-bounds", "A ceiling on one product", label="5.5", anchor_id="s5-5", aliases=("ch26",)),
    Chapter(29, "27-primal-dual", "Prices first, then a plan", label="5.6", anchor_id="s5-6", aliases=("ch27",)),
    Chapter(30, "interior-point", "Through the middle", label="6.1", anchor_id="s6-1", part="Chapter 6 · Today"),
    Chapter(31, "solver-business", "Solvers as a business", label="6.2", anchor_id="s6-2"),
    Chapter(32, "gpu-solvers", "Solvers on graphics chips", label="6.3", anchor_id="s6-3"),
]

# A second copy of src/linprog's corner search, so the pages need no server.
# tests/test_sandbox.py runs it through node against the Python.
MATHS = r"""
const USE   = [[1, 2], [1, 1]];   // lathe, press hours per batch of 3-ply, of 5-ply
const STOCK = [32, 20];
const VALUE = [3, 5];             // thousand roubles per batch

function feasible(x, A, b) {
  if (x[0] < -1e-9 || x[1] < -1e-9) return false;
  for (let i = 0; i < A.length; i++)
    if (A[i][0] * x[0] + A[i][1] * x[1] > b[i] + 1e-9) return false;
  return true;
}

function corners(A, b) {
  const lines = A.map((r, i) => [r[0], r[1], b[i]]).concat([[1, 0, 0], [0, 1, 0]]);
  const out = [];
  for (let i = 0; i < lines.length; i++)
    for (let j = i + 1; j < lines.length; j++) {
      const [a1, b1, r1] = lines[i], [a2, b2, r2] = lines[j];
      const det = a1 * b2 - a2 * b1;
      if (Math.abs(det) < 1e-12) continue;
      const x = [(r1 * b2 - r2 * b1) / det, (a1 * r2 - a2 * r1) / det];
      if (feasible(x, A, b) && !out.some(p => Math.abs(p[0] - x[0]) < 1e-9 &&
                                              Math.abs(p[1] - x[1]) < 1e-9))
        out.push(x);
    }
  return out;
}

// Every corner that ties for best, not just the first one found, because the
// page has to say so when a whole edge ties.
function bestCorners(c, A, b) {
  const pts = corners(A, b);
  const value = p => c[0] * p[0] + c[1] * p[1];
  const top = Math.max(...pts.map(value));
  return { value: top, at: pts.filter(p => Math.abs(value(p) - top) < 1e-9) };
}

function money(thousands) {
  return Math.round(thousands * 1000).toLocaleString("en-US") + " roubles";
}
"""

SANDBOXES = [
    Sandbox(10, "Change what each sheet is worth",
     "The mill, with the value of each batch under your control. The dashed "
     "line is every plan with the same value as the best one.",
     "Start 5-ply at 5,000 roubles per batch and lower it slowly. Nothing "
     "happens, and then the best plan jumps to a different corner. Find the "
     "value where two corners tie.",
     slider("pt", "value of a 3-ply batch (thousand roubles)", 0.5, 8, 0.25, 3)
     + slider("pf", "value of a 5-ply batch (thousand roubles)", 0.5, 8, 0.25, 5),
     r"""
const cv = document.getElementById("c"), out = document.getElementById("out");
const pt = document.getElementById("pt"), pf = document.getElementById("pf");
function draw() {
  const c = [+pt.value, +pf.value];
  document.getElementById("ptv").textContent = money(c[0]);
  document.getElementById("pfv").textContent = money(c[1]);
  const p = Plot(cv, 0, 23, 0, 18.5);
  p.clear(); p.grid(2, 2); p.axes("3-ply batches t", "5-ply batches f", 4, 4);
  const pts = sortRound(corners(USE, STOCK));
  p.polygon(pts, p.P.plan, p.P.plan);
  for (let i = 0; i < USE.length; i++)
    p.line(0, STOCK[i] / USE[i][1], 23, (STOCK[i] - 23 * USE[i][0]) / USE[i][1], p.P.muted, 1.1);
  const best = bestCorners(c, USE, STOCK);
  p.line(0, best.value / c[1], 23, (best.value - 23 * c[0]) / c[1], p.P.ink, 1.6, [6, 3]);
  for (const q of pts) p.dot(q[0], q[1], p.P.muted, 3.5);
  for (const q of best.at) p.dot(q[0], q[1], p.P.plan, 7);
  const plan = q => q[0] + " batches of 3-ply, " + q[1] + " batches of 5-ply";
  out.textContent = (best.at.length > 1
    ? "a tie: every plan on the edge between\n  " + best.at.map(plan).join("\n  ") +
      "\nearns the same"
    : "best plan   " + plan(best.at[0])) +
    "\nvalue       " + money(best.value);
}
pt.addEventListener("input", draw); pf.addEventListener("input", draw);
window.addEventListener("resize", draw);
document.addEventListener("themechange", draw);
draw();
""",
     "The page checks all four corners and keeps the highest value. That only "
     "works because a best plan is always at a corner, which is what chapter "
     "2 argues."),
]

TOPIC = Topic(
    slug="linear-programming",
    root=ROOT,
    title="Plans and prices: linear programming",
    blurb=("Linear programming from Kantorovich's plywood mill, following Tovey's Linear "
           "Optimization and Duality, with every number checked by code."),
    chapters=CHAPTERS,
    sandboxes=SANDBOXES,
    maths=MATHS,
    heading="# Plans and prices",
)

if __name__ == "__main__":
    main(TOPIC, sys.argv[1:])
