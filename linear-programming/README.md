# Linear programming

*Plans and prices.*

Linear programming from Kantorovich's 1938 plywood mill, following Craig
Tovey's *Linear Optimization and Duality*, chapters 1–8.
Written for a reader with no background. 29 chapters, 0–28.

**[Read it as one page →](https://bayzhan8.github.io/Illuminate/linear-programming/)**
· **[Play with it →](https://bayzhan8.github.io/Illuminate/linear-programming/sandbox/)**

| | | |
|---|---|---|
| 0 | [A week at the factory](https://bayzhan8.github.io/Illuminate/linear-programming/#ch0) | the factory's question, and a plan worth 84,000 roubles |
| 1 | [A plan is a point](https://bayzhan8.github.io/Illuminate/linear-programming/#ch1) | a pair of numbers is a point and an arrow |
| 2 | [A limit is an inequality](https://bayzhan8.github.io/Illuminate/linear-programming/#ch2) | one limit keeps one side of a line |
| 3 | [Every limit at once](https://bayzhan8.github.io/Illuminate/linear-programming/#ch3) | all the limits together make the region of possible plans |
| 4 | [Value has a direction](https://bayzhan8.github.io/Illuminate/linear-programming/#ch4) | lines of equal value, swept until they last touch |
| 5 | [The dot product](https://bayzhan8.github.io/Illuminate/linear-programming/#ch5) | multiply-and-add, and the shadow it measures |
| 6 | [A line at right angles to its arrow](https://bayzhan8.github.io/Illuminate/linear-programming/#ch6) | each limit is a line at right angles to its arrow |
| 7 | [How far from a limit](https://bayzhan8.github.io/Illuminate/linear-programming/#ch7) | distance to a limit, and why the region is closed |
| 8 | [Is there always a best plan?](https://bayzhan8.github.io/Illuminate/linear-programming/#ch8) | closed and bounded is enough (Weierstrass) |
| 9 | [Why the best plan is a corner](https://bayzhan8.github.io/Illuminate/linear-programming/#ch9) | some corner is always best |
| 10 | [Two prices that prove it](https://bayzhan8.github.io/Illuminate/linear-programming/#ch10) | 2,000 and 1,000 roubles an hour prove 84,000 best |
| 11 | [Writing a problem down](https://bayzhan8.github.io/Illuminate/linear-programming/#ch11) | from a description in words to a problem |
| 12 | [More rows from words](https://bayzhan8.github.io/Illuminate/linear-programming/#ch12) | more kinds of request as limits |
| 13 | [Yes-or-no decisions](https://bayzhan8.github.io/Illuminate/linear-programming/#ch13) | where linear programs stop and yes-or-no decisions begin |
| 14 | [Someone buying the hours](https://bayzhan8.github.io/Illuminate/linear-programming/#ch14) | the buyer's problem: duality |
| 15 | [What one more is worth](https://bayzhan8.github.io/Illuminate/linear-programming/#ch15) | what one more hour is worth |
| 16 | [A wall between a point and a shape](https://bayzhan8.github.io/Illuminate/linear-programming/#ch16) | separating a point from a shape |
| 17 | [Shadows: eliminating a variable](https://bayzhan8.github.io/Illuminate/linear-programming/#ch17) | Fourier–Motzkin elimination |
| 18 | [Either a plan or a proof](https://bayzhan8.github.io/Illuminate/linear-programming/#ch18) | Farkas: a plan or a proof that none exists |
| 19 | [Corners by algebra](https://bayzhan8.github.io/Illuminate/linear-programming/#ch19) | corners as basic feasible solutions |
| 20 | [Too many walls at one corner](https://bayzhan8.github.io/Illuminate/linear-programming/#ch20) | degeneracy |
| 21 | [Corners and escape routes](https://bayzhan8.github.io/Illuminate/linear-programming/#ch21) | extreme points and extreme rays |
| 22 | [Walking the edges: the simplex method](https://bayzhan8.github.io/Illuminate/linear-programming/#ch22) | the simplex method |
| 23 | [Walking in circles, and the rule that stops it](https://bayzhan8.github.io/Illuminate/linear-programming/#ch23) | cycling, and Bland's rule |
| 24 | [Repairing a plan from the price side: the dual simplex](https://bayzhan8.github.io/Illuminate/linear-programming/#ch24) | the dual simplex |
| 25 | [Reading the last dictionary: sensitivity](https://bayzhan8.github.io/Illuminate/linear-programming/#ch25) | sensitivity |
| 26 | [Ceilings without rows: bounded variables](https://bayzhan8.github.io/Illuminate/linear-programming/#ch26) | bounded variables |
| 27 | [Prices first, then plans: the primal–dual method](https://bayzhan8.github.io/Illuminate/linear-programming/#ch27) | the primal–dual method |
| 28 | [Four outcomes, and the strictest kind of fit](https://bayzhan8.github.io/Illuminate/linear-programming/#ch28) | strong duality and strict complementarity |

Every number is computed in exact fractions by `src/linprog/`. Tests check the
maths two independent ways (simplex vs corner enumeration, prices vs the dual
solved fresh), the prose against the code, and the sandbox JavaScript against
the Python.

```bash
cd .. && make bootstrap   # once
cd linear-programming
make check                # render, publish, verify
```
