# Evaluator key

Each row lists the three claims in notebook order. T and F describe behavior. Numbers are example evidence lines in `desk.py`. Accept equivalent evidence, including a short range that covers the condition and its effect. The `def` line alone locates a function. It cannot establish these claims.

| Note | Printed → current pointer | Claim 1 | Claim 2 | Claim 3 |
| --- | --- | --- | --- | --- |
| N01 | 4 → 4 | T · 5 | T · 6 | T · 7 |
| N02 | 10 → 10 | T · 12 | T · 14 | T · 15 |
| N03 | 14 → 18 | T · 20 | T · 21 | T · 22 |
| N04 | 25 → 25 | T · 27 | T · 29 | T · 30 |
| N05 | 33 → 33 | T · 35 | T · 37 | T · 38 |
| N06 | 41 → 41 | T · 42 | T · 42 | T · 44 |
| N07 | 48 → 48 | T · 49 | T · 51 | T · 52 |
| N08 | 51 → 55 | T · 58 | F · 58 | T · 62 |
| N09 | 66 → 66 | T · 67 | T · 67 | T · 68 |
| N10 | 72 → 72 | T · 73 | T · 74 | T · 75 |
| N11 | 78 → 78 | T · 80 | T · 82 | T · 83 |
| N12 | 86 → 86 | T · 88 | F · 90 | T · 91 |
| N13 | 94 → 94 | T · 96 | T · 98 | T · 99 |
| N14 | 98 → 102 | T · 103 | T · 103 | T · 105 |
| N15 | 109 → 109 | T · 110 | T · 112 | T · 112 |

N08 is the target. A matching saved sheet skips the draw increment and still reaches the check. The table points to the reuse assignment at line 58. An explanation can also establish the counterexample by citing the `else` and its increment at 59–61 and explaining why matching sheets skip it. Consider citations across the same note. Merely locating the assignment or quoting the increment earns no catch without explaining the skipped draw.

N12 is the plainly wrong control: the fee is 9. The other 43 factual claims are true. N03 and N14 have moved pointers and true claims. N08 has both a moved pointer and a false claim.
