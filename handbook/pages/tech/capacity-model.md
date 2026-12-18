# Capacity model

The model behind PRJ-001 answers one question: which stage limits the line, and what is it worth to remove that limit?
It is in `data/generator/calc.py`, with a TypeScript port in `web/src/lib/calc.ts`.

## Material flow

Moulding feeds three stages in series: conveyor, sorting, and buffer and packaging. A serial line is only as fast as its slowest stage.

| Step | Formula |
| --- | --- |
| Good elements per hour | machines × cavities × 3600 / cycle time × availability × (1 − scrap rate) |
| Boxes per hour from moulding | good elements per hour / 800 |
| Effective capacity of a stage | design capacity × availability |
| Throughput | the smallest of moulding output and every effective capacity |
| Shortfall | moulding output − throughput |
| Hours until the buffer is full | buffer size / shortfall |

If no stage is slower than moulding, the bottleneck is reported as `moulding`. This is the goal, because moulding is the expensive part of the line.

Try it with your own numbers in the [Material Flow Lab](https://tomasz-grzeskowiak.github.io/brickops/flow-lab).

## Business case

| Step | Formula |
| --- | --- |
| Extra boxes per year | recovered boxes per hour × operating hours |
| Net annual benefit | extra boxes × contribution per box + other savings − extra operating cost |
| Simple payback | investment / net annual benefit |
| NPV | the sum of discounted annual benefits − investment |

Payback is empty when the net benefit is zero or negative. A large number there would look like a slow payback, when the investment in fact never pays back.

## What the model leaves out

- **Variability.** It is a steady-state model. Real machines stop and start, so a real line loses more than the model shows.
- **Breakdowns and shifts.** Availability is an average and does not say when the stops happen.
- **Demand.** Every recovered box is assumed to be sold at the same contribution.

These limits are acceptable for a first decision about whether a bottleneck exists. They are not enough to size a buffer, which would need a time-based simulation.

The results for PRJ-001 are in the [case study](../prj-001/case-study.md).
