# Benchmark

Conformance shows that an adapter follows the process. This asks whether the process helps, by giving the same task to plain Claude Code and to the factory and scoring both with tests neither one sees.

```bash
scripts/benchmark.py control
scripts/benchmark.py factory
```

Each command makes real model calls. `--budget-usd` limits the spend (default 5). Work happens in a disposable copy under `.work/`.

- `project/` is what the agent starts with.
- `ISSUE.md` is the control's request. The same text is the `problem` in the factory's specification.
- `acceptance/` is copied in only after delivery. Failures are reported as `escaped_defects`.

## Results

| Date | Case | Arm | Hidden tests passed | Time | Cost | Rework |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 2026-12-25 | reservations | control | 13 of 13 | 47s | $0.45 | n/a |
| 2026-12-25 | reservations | factory | 13 of 13 | 88s | $0.85 | 0 |

One run per arm, on Claude Code 2.1.355 with the operator's own settings. Both arms received the same starting project and issue text. The factory received a prewritten specification, so its reported time and cost exclude specification drafting; this is a delivery comparison, not a complete brief-to-branch comparison. The factory cost about twice as much and found no extra defects, so this case doesn't separate the two. It needs harder cases, ideally real issues from existing repositories, and repeated runs before any claim about quality.
