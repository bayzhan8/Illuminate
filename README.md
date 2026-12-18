# Illuminate

Optimisation, drawn. Interactive guides to operations research.

**[Explore the live site](https://bayzhan8.github.io/Illuminate/)**

[![Illuminate homepage with the first guide and its feasible-region diagram](assets/preview-home.png)](https://bayzhan8.github.io/Illuminate/)

## In motion

| | |
|:---:|:---:|
| ![Mill plan and prices converge on a shared scale](linear-programming/chapters/14-buying-the-hours/offer.gif)<br>**Duality** — The mill’s best plan meets the buyer’s lowest bill. | ![A simplex pivot links movement on an edge to a changing dictionary](linear-programming/chapters/22-simplex/pivot.gif)<br>**Simplex** — One pivot, in the polygon and the equations. |
| ![A target leaves the cone and a separating line appears](linear-programming/chapters/18-plan-or-proof/cone.gif)<br>**Farkas’ lemma** — A line separates an unreachable target. | ![The assignment graph gains edges as slacks reach zero](linear-programming/chapters/27-primal-dual/hungarian.gif)<br>**Assignment** — Zero slacks reveal a perfect matching. |

## Topics

| Guide | Covers | |
|---|---|---|
| [Linear programming](https://bayzhan8.github.io/Illuminate/linear-programming/) | six chapters, from Kantorovich’s mill through duality and simplex to GPU solvers | [Sandbox](https://bayzhan8.github.io/Illuminate/linear-programming/sandbox/) |
| [LP duality](https://bayzhan8.github.io/Illuminate/lp-duality/) | Shadow prices and sensitivity | [Sandbox](https://bayzhan8.github.io/Illuminate/lp-duality/sandbox/) |
| [Corners vs. centre](https://bayzhan8.github.io/Illuminate/corners-vs-centre/) | Simplex, Klee–Minty and interior-point methods | [Sandbox](https://bayzhan8.github.io/Illuminate/corners-vs-centre/sandbox/) |
| [LP on GPU](https://bayzhan8.github.io/Illuminate/lp-on-gpu/) | First-order methods for linear programming | [Sandbox](https://bayzhan8.github.io/Illuminate/lp-on-gpu/sandbox/) |
| [Branch and price](https://bayzhan8.github.io/Illuminate/branch-and-price/) | Cutting stock and column generation | [Sandbox](https://bayzhan8.github.io/Illuminate/branch-and-price/sandbox/) |
| [Solvers](https://bayzhan8.github.io/Illuminate/solvers/) | Presolve and solver choice | [Sandbox](https://bayzhan8.github.io/Illuminate/solvers/sandbox/) |
| [Queues](https://bayzhan8.github.io/Illuminate/queues/) | Little’s law, utilisation and waiting time | [Sandbox](https://bayzhan8.github.io/Illuminate/queues/sandbox/) |

## Run locally

```sh
git clone https://github.com/bayzhan8/Illuminate.git
cd Illuminate
python3 -m http.server 8000
```

Open [localhost:8000](http://localhost:8000/). The built pages are checked in.

[MIT licence](LICENSE)
