# Linear programming

*Plans and prices.*

Linear programming from Kantorovich's 1938 plywood mill, following Craig
Tovey's *Linear Optimization and Duality*, chapters 1–8.
Written for a reader with no background: an opening, then six chapters of
short sections, from the picture through modeling, duality, polyhedra and the
simplex method to the solvers in use today.

**[Read it as one page →](https://bayzhan8.github.io/Illuminate/linear-programming/)**
· **[Play with it →](https://bayzhan8.github.io/Illuminate/linear-programming/sandbox/)**

| | | |
|---|---|---|
| 0 | [A week at the factory](https://bayzhan8.github.io/Illuminate/linear-programming/#ch0) | the factory's question, and a plan worth 84,000 roubles |
| | **Chapter 1 · The picture** | |
| 1.1 | [A plan is a point](https://bayzhan8.github.io/Illuminate/linear-programming/#s1-1) | a pair of numbers is a point and an arrow |
| 1.2 | [A limit is an inequality](https://bayzhan8.github.io/Illuminate/linear-programming/#s1-2) | one limit keeps one side of a line |
| 1.3 | [Every limit at once](https://bayzhan8.github.io/Illuminate/linear-programming/#s1-3) | all the limits together make the region of possible plans |
| 1.4 | [Value has a direction](https://bayzhan8.github.io/Illuminate/linear-programming/#s1-4) | lines of equal value, swept until they last touch |
| 1.5 | [The dot product](https://bayzhan8.github.io/Illuminate/linear-programming/#s1-5) | multiply-and-add, and the shadow it measures |
| 1.6 | [A line at right angles to its arrow](https://bayzhan8.github.io/Illuminate/linear-programming/#s1-6) | each limit is a line at right angles to its arrow |
| 1.7 | [How far from a limit](https://bayzhan8.github.io/Illuminate/linear-programming/#s1-7) | distance to a limit, and why the region is closed |
| 1.8 | [Is there always a best plan?](https://bayzhan8.github.io/Illuminate/linear-programming/#s1-8) | closed and bounded is enough (Weierstrass) |
| 1.9 | [Why the best plan is a corner](https://bayzhan8.github.io/Illuminate/linear-programming/#s1-9) | some corner is always best |
| 1.10 | [Two prices that prove it](https://bayzhan8.github.io/Illuminate/linear-programming/#s1-10) | 2,000 and 1,000 roubles an hour prove 84,000 best |
| | **Chapter 2 · Modeling** | |
| 2.1 | [Writing a problem down](https://bayzhan8.github.io/Illuminate/linear-programming/#s2-1) | from a description in words to a problem |
| 2.2 | [More rows from words](https://bayzhan8.github.io/Illuminate/linear-programming/#s2-2) | more kinds of request as limits |
| 2.3 | [Yes-or-no decisions](https://bayzhan8.github.io/Illuminate/linear-programming/#s2-3) | where linear programs stop and yes-or-no decisions begin |
| | **Chapter 3 · Duality** | |
| 3.1 | [Someone buying the hours](https://bayzhan8.github.io/Illuminate/linear-programming/#s3-1) | the buyer's problem: duality |
| 3.2 | [What one more hour is worth](https://bayzhan8.github.io/Illuminate/linear-programming/#s3-2) | what one more hour is worth |
| 3.3 | [Prices as penalties](https://bayzhan8.github.io/Illuminate/linear-programming/#s3-3) | the dual from the Lagrangian, and the saddle point |
| | **Chapter 4 · Polyhedra** | |
| 4.1 | [A line between a point and a shape](https://bayzhan8.github.io/Illuminate/linear-programming/#s4-1) | separating a point from a shape |
| 4.2 | [Eliminating a variable](https://bayzhan8.github.io/Illuminate/linear-programming/#s4-2) | Fourier–Motzkin elimination |
| 4.3 | [Either a plan or a proof](https://bayzhan8.github.io/Illuminate/linear-programming/#s4-3) | Farkas: a plan or a proof that none exists |
| 4.4 | [Corners by algebra](https://bayzhan8.github.io/Illuminate/linear-programming/#s4-4) | corners as basic feasible solutions |
| 4.5 | [Too many limits at one corner](https://bayzhan8.github.io/Illuminate/linear-programming/#s4-5) | degeneracy |
| 4.6 | [Corners and escape routes](https://bayzhan8.github.io/Illuminate/linear-programming/#s4-6) | extreme points and extreme rays |
| 4.7 | [The prices always exist](https://bayzhan8.github.io/Illuminate/linear-programming/#s4-7) | strong duality and strict complementarity |
| | **Chapter 5 · Simplex** | |
| 5.1 | [Walking from corner to corner](https://bayzhan8.github.io/Illuminate/linear-programming/#s5-1) | the simplex method |
| 5.2 | [Walking in circles, and the rule that stops it](https://bayzhan8.github.io/Illuminate/linear-programming/#s5-2) | cycling, and Bland's rule |
| 5.3 | [Repairing a plan from the price side](https://bayzhan8.github.io/Illuminate/linear-programming/#s5-3) | the dual simplex |
| 5.4 | [How far the answer holds](https://bayzhan8.github.io/Illuminate/linear-programming/#s5-4) | sensitivity |
| 5.5 | [A ceiling on one product](https://bayzhan8.github.io/Illuminate/linear-programming/#s5-5) | bounded variables |
| 5.6 | [Prices first, then a plan](https://bayzhan8.github.io/Illuminate/linear-programming/#s5-6) | the primal–dual method |
| | **Chapter 6 · Today** | |
| 6.1 | [Through the middle](https://bayzhan8.github.io/Illuminate/linear-programming/#s6-1) | Khachiyan, Karmarkar, barrier methods and the central path |
| 6.2 | [Solvers as a business](https://bayzhan8.github.io/Illuminate/linear-programming/#s6-2) | CPLEX, Gurobi, Xpress, HiGHS, and where the speed came from |
| 6.3 | [Solvers on graphics chips](https://bayzhan8.github.io/Illuminate/linear-programming/#s6-3) | PDLP from Google, and first-order methods on graphics chips |

Every number is computed in exact fractions by `src/linprog/`. Tests check the
maths two independent ways (simplex vs corner enumeration, prices vs the dual
solved fresh), the prose against the code, and the sandbox JavaScript against
the Python.

```bash
cd .. && make bootstrap   # once
cd linear-programming
make check                # render, publish, verify
```
