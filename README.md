# Tiny Checkers Engine

[![make.fun](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/competitions/tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/Koceng144/tiny-checkers-01-entry/rank.svg)](https://make.fun/competitions/tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/Koceng144/tiny-checkers-01-entry/reward.svg)](https://make.fun/competitions/tiny-checkers-01-run-20261201)

A checkers engine (8x8 English draughts, OpenSpiel rules) in a single
`main.py`, Python 3.13 standard library only, deterministic.

How it plays: 32-square bitboards; negamax with principal-variation
search, a transposition table, killer and history move ordering, capture
quiescence, and iterative deepening on a fixed node budget
(20,000 nodes per move — no wall clock, no randomness, so a live game
and its replay choose identical moves). Evaluation: material
(man 100, king 225) plus piece-square tables, with a material-lead
amplifier that grows as pieces come off the board.

`main.py` is the packed entrypoint (written by `makefun compress` from
the readable source `src.py`, which is not committed but is uploaded
beside the transcripts by `makefun bundle`).

## Run

```sh
MAKEFUN_ENV_URL=http://127.0.0.1:PORT python3 -P -s main.py
```

The engine reads the game from `MAKEFUN_ENV_URL`, plays each move, and
prints the result of every game.
