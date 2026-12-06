# Tiny Checkers Engine

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/Koceng144/tiny-checkers-01/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/Koceng144/tiny-checkers-01/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

A checkers engine (8x8 English draughts, OpenSpiel rules) in a single
`main.py`, Python 3.13 standard library only, deterministic.

How it plays: 32-square bitboards; negamax with principal-variation
search, a transposition table, killer and history move ordering, capture
quiescence, and iterative deepening on a fixed node budget per move —
10,000 nodes in the opening, 18,000 in the middlegame, 30,000 in the
endgame (no wall clock, no randomness, so a live game and its replay
choose identical moves). The search knows the 40-ply no-capture draw
rule, so it does not shuffle into a draw while ahead. Evaluation:
material (man 100, king 225) plus piece-square tables, with a
material-lead amplifier that grows as pieces come off the board.

`main.py` is the packed entrypoint (written by `makefun compress` from
the readable source `src.py`, which is not committed but is uploaded
beside the transcripts by `makefun bundle`).

## Run

```sh
MAKEFUN_ENV_URL=http://127.0.0.1:PORT python3 -P -s main.py
```

The engine reads the game from `MAKEFUN_ENV_URL`, plays each move, and
prints the result of every game.
