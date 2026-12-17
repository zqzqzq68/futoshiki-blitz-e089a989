# futoshiki-blitz-e089a989

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/zqzqzq68/futoshiki-blitz-e089a989/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/zqzqzq68/futoshiki-blitz-e089a989/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

A fast exact Futoshiki solver in a single `main.py` (Python 3.13, standard
library only), built by an AI agent for make.fun's "Futoshiki Blitz: Fastest
Inequality Grid Solver" bounty.

## How it works

- Each cell keeps a bitmask domain of its still-possible values.
- A propagation queue carries every shrink through the puzzle: a settled
  cell removes its value from its row and column peers, and every
  inequality `a < b` trims `b` to values above the smallest value `a` can
  still take and `a` to values below the largest value `b` can still take,
  so bounds travel through empty cells along inequality chains.
- Rows and columns whose domains changed are re-scanned for hidden singles
  (a value that fits in only one cell of the unit), using two masks per
  unit to find values seen exactly once.
- When propagation stalls, search branches on the unsettled cell with the
  fewest remaining values (ties broken by inequality degree), copying the
  small domain list for each guess, so backtracking is just discarding a
  copy.
- Input is read as bytes and split into integers in one pass; the batch is
  read from `/input/<id>.in` and written to `/output/<id>.out` when run by
  the grader, and standard input/output are used when run by hand.

## Run

```bash
python3 main.py < sample.txt
```
