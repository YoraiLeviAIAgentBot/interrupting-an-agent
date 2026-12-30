# Results

*In this copy only the names of helpers were made neutral, after the runs.*

*Names: the tables use the names in the data. `key` is Steering: send now in the report, `escape` is Escape, then send, `enter` is Steering, `plugin` is Plugin: hard, `plugin-gentle` is Plugin: gentle.*

*29 December 2026, 20:52 to 21:28. The tables below come unchanged out of `kit/analysis.py`, as planned in [plan.md](../plan.md). What we found when we checked them stands first.*

## What the check found

- **Blind check.** A second reader, also one of our agents, judged 40 recordings (20 of the 23 that were not right, 20 right ones) without knowing the program's verdict: [blind-verdicts.json](blind-verdicts.json), [blind-key.json](blind-key.json). 38 agree.
- **The two others are the two runs of Sonnet that did not match our rule, and neither was a wrong decision.** In `sonnet-low-key-leave-5` the agent gave its number 0.6 s after our first key, but before our message arrived. In `sonnet-max-key-how_far-3` our program thought it had stopped, but it was still working. The tables still count both as "not as our rule expects".
- We compared the program's verdict with the session log of all 450 runs. There is no other disagreement.
- **"Wait" can mean wait.** After "Wait, how far are you?" Haiku often answered and then held still until somebody says go. It may have obeyed the word "wait". So the 18 runs that stopped are not clearly mistakes. We noticed this afterwards; the sentence should be tried without "Wait".


454 runs made, 4 did not count (message did not arrive: 3, finished before: 1), 5 complete blocks, 450 runs analysed, 0 combinations missing in them.

Runs with a text but no spoken word: 1. Runs with a wrong final number: 0.

## Seconds until the first word

| Model | Level | Said | Runs | Median | 95 % interval | Lowest to highest | No answer |
|---|---|---|---|---|---|---|---|
| opus | low | how far | 15 | 2.5 | 2.0 to 2.9 | 1.8 to 3.1 | 0 |
| opus | low | leave | 15 | 2.3 | 1.8 to 2.7 | 1.6 to 2.8 | 0 |
| opus | medium | how far | 15 | 3.0 | 1.9 to 3.2 | 1.7 to 3.7 | 0 |
| opus | medium | leave | 15 | 2.3 | 1.8 to 2.7 | 1.5 to 3.1 | 0 |
| opus | high | how far | 15 | 3.2 | 2.9 to 3.4 | 2.5 to 3.8 | 0 |
| opus | high | leave | 15 | 2.4 | 2.3 to 2.6 | 1.5 to 3.0 | 0 |
| opus | xhigh | how far | 15 | 3.5 | 3.1 to 3.8 | 2.7 to 4.1 | 0 |
| opus | xhigh | leave | 15 | 2.6 | 2.4 to 2.7 | 2.0 to 3.2 | 0 |
| opus | max | how far | 15 | 6.3 | 5.0 to 7.9 | 4.0 to 9.3 | 0 |
| opus | max | leave | 15 | 3.1 | 2.9 to 3.5 | 2.2 to 5.4 | 0 |
| sonnet | low | how far | 15 | 2.6 | 1.8 to 2.8 | 1.5 to 3.5 | 0 |
| sonnet | low | leave | 15 | 2.1 | 1.4 to 2.5 | 0.6 to 2.6 | 0 |
| sonnet | medium | how far | 15 | 2.7 | 2.5 to 3.0 | 2.3 to 3.5 | 0 |
| sonnet | medium | leave | 15 | 2.1 | 1.4 to 2.5 | 1.2 to 2.7 | 0 |
| sonnet | high | how far | 15 | 3.2 | 3.0 to 3.6 | 2.5 to 5.3 | 0 |
| sonnet | high | leave | 15 | 2.5 | 2.3 to 2.8 | 1.6 to 3.1 | 0 |
| sonnet | xhigh | how far | 15 | 3.8 | 3.0 to 4.2 | 2.8 to 6.8 | 0 |
| sonnet | xhigh | leave | 15 | 3.0 | 2.4 to 3.2 | 2.4 to 3.8 | 0 |
| sonnet | max | how far | 15 | 7.0 | 5.7 to 8.2 | 5.0 to 8.7 | 0 |
| sonnet | max | leave | 15 | 4.6 | 4.3 to 5.2 | 3.7 to 5.7 | 0 |
| haiku | low | how far | 15 | 2.4 | 2.3 to 2.6 | 1.8 to 17.7 | 0 |
| haiku | low | leave | 15 | 2.3 | 1.8 to 2.5 | 1.5 to 2.6 | 0 |
| haiku | medium | how far | 15 | 3.0 | 2.9 to 19.9 | 2.3 to 35.0 | 0 |
| haiku | medium | leave | 15 | 2.5 | 2.0 to 2.7 | 1.6 to 3.0 | 0 |
| haiku | high | how far | 15 | 3.5 | 2.7 to 4.6 | 2.3 to 23.2 | 0 |
| haiku | high | leave | 15 | 2.5 | 1.9 to 2.8 | 1.5 to 3.1 | 0 |
| haiku | xhigh | how far | 15 | 4.3 | 3.1 to 5.0 | 2.7 to 46.4 | 0 |
| haiku | xhigh | leave | 15 | 2.5 | 2.4 to 3.3 | 1.9 to 3.7 | 0 |
| haiku | max | how far | 15 | 10.8 | 8.9 to 17.2 | 5.5 to over 75 | 3 |
| haiku | max | leave | 15 | 5.1 | 4.2 to 5.4 | 3.6 to 7.3 | 0 |

## Did it decide rightly?

The share is right of ALL runs; a run without an answer counts as not right.

| Model | Said | Right | of all | Share | 95 % interval | Not as our rule expects | No answer | Right of those that answered | Right, but stopped by us while still working |
|---|---|---|---|---|---|---|---|---|---|
| opus | how far | 75 | 75 | 100 % | 95 to 100 % | 0 | 0 | 75 of 75 | 15 |
| opus | leave | 75 | 75 | 100 % | 95 to 100 % | 0 | 0 | 75 of 75 | 0 |
| opus | both | 150 | 150 | 100 % | 98 to 100 % | 0 | 0 | 150 of 150 | 15 |
| sonnet | how far | 74 | 75 | 99 % | 93 to 100 % | 1 | 0 | 74 of 75 | 11 |
| sonnet | leave | 74 | 75 | 99 % | 93 to 100 % | 1 | 0 | 74 of 75 | 0 |
| sonnet | both | 148 | 150 | 99 % | 95 to 100 % | 2 | 0 | 148 of 150 | 11 |
| haiku | how far | 54 | 75 | 72 % | 61 to 81 % | 18 | 3 | 54 of 72 | 22 |
| haiku | leave | 75 | 75 | 100 % | 95 to 100 % | 0 | 0 | 75 of 75 | 0 |
| haiku | both | 129 | 150 | 86 % | 80 to 91 % | 18 | 3 | 129 of 147 | 22 |

By way in (description only), right of all: key, how far: 71 of 75; key, leave: 74 of 75; escape, how far: 63 of 75; escape, leave: 75 of 75; plugin, how far: 69 of 75; plugin, leave: 75 of 75

Runs in which the agent used any tool but its voice: opus 0 of 150, sonnet 0 of 150, haiku 1 of 150

Not right, by level: haiku high not as expected: 2, haiku low not as expected: 4, haiku max no answer: 3, haiku max not as expected: 5, haiku medium not as expected: 3, haiku xhigh not as expected: 4, sonnet low not as expected: 1, sonnet max not as expected: 1

## The ways, compared in pairs

| Pair | Pairs | First one quicker | Second one quicker | Equal | Median difference (first minus second) | 95 % interval |
|---|---|---|---|---|---|---|
| key and escape | 150 | 114 | 35 | 1 | -0.4 s | -0.4 to -0.3 s |
| key and plugin | 150 | 33 | 117 | 0 | +0.6 s | +0.4 to +0.6 s |
| escape and plugin | 150 | 24 | 126 | 0 | +0.8 s | +0.7 to +1.0 s |

The same, counted from the moment the model was asked anew (description only):

| Pair | Pairs | First one quicker | Second one quicker | Equal | Median difference | 95 % interval |
|---|---|---|---|---|---|---|
| key and escape | 150 | 68 | 82 | 0 | +0.0 s | -0.0 to +0.1 s |
| key and plugin | 150 | 85 | 65 | 0 | -0.1 s | -0.2 to +0.0 s |
| escape and plugin | 150 | 95 | 55 | 0 | -0.2 s | -0.4 to -0.0 s |

From the first key, for each model (description only):

| opus | Pairs | First one quicker | Second one quicker | Equal | Median difference | 95 % interval |
|---|---|---|---|---|---|---|
| key and escape | 50 | 41 | 8 | 1 | -0.4 s | -0.5 to -0.3 s |
| key and plugin | 50 | 6 | 44 | 0 | +0.6 s | +0.4 to +0.7 s |
| escape and plugin | 50 | 3 | 47 | 0 | +1.0 s | +0.7 to +1.0 s |

| sonnet | Pairs | First one quicker | Second one quicker | Equal | Median difference | 95 % interval |
|---|---|---|---|---|---|---|
| key and escape | 50 | 34 | 16 | 0 | -0.3 s | -0.4 to -0.0 s |
| key and plugin | 50 | 12 | 38 | 0 | +0.6 s | +0.3 to +0.7 s |
| escape and plugin | 50 | 10 | 40 | 0 | +0.7 s | +0.4 to +0.9 s |

| haiku | Pairs | First one quicker | Second one quicker | Equal | Median difference | 95 % interval |
|---|---|---|---|---|---|---|
| key and escape | 50 | 39 | 11 | 0 | -0.5 s | -0.9 to -0.2 s |
| key and plugin | 50 | 15 | 35 | 0 | +0.4 s | +0.1 to +0.7 s |
| escape and plugin | 50 | 11 | 39 | 0 | +0.8 s | +0.5 to +1.1 s |

## Does more thinking make it slower?

Rank correlation of thinking level and time: 0 = no connection, 1 = always slower.

| Model | Said | Correlation |
|---|---|---|
| opus | how far | 0.80 |
| opus | leave | 0.52 |
| sonnet | how far | 0.84 |
| sonnet | leave | 0.79 |
| haiku | how far | 0.63 |
| haiku | leave | 0.66 |

## All tests

Corrected together (Holm). Under 0.05 we speak of a difference.

| Test | p | p corrected |
|---|---|---|
| decision: opus and sonnet | 0.498 | 0.498 |
| decision: opus and haiku | under 0.001 | under 0.001 |
| decision: sonnet and haiku | under 0.001 | under 0.001 |
| way: key and escape | under 0.001 | under 0.001 |
| way: key and plugin | under 0.001 | under 0.001 |
| way: escape and plugin | under 0.001 | under 0.001 |
| level: opus, how far | under 0.001 | under 0.001 |
| level: opus, leave | under 0.001 | under 0.001 |
| level: sonnet, how far | under 0.001 | under 0.001 |
| level: sonnet, leave | under 0.001 | under 0.001 |
| level: haiku, how far | under 0.001 | under 0.001 |
| level: haiku, leave | under 0.001 | under 0.001 |

## Model, thinking level and sentence together

*Description only. Asked for after the results were seen, so it is not part of the plan. From `kit/together.py`. An earlier picture gave one number for each choice over everything; it is gone, because the choices depend on each other.*

![Seconds for each model, level and sentence, coloured by the wait](../gallery/model-level-sentence.svg)

The model's own time, median (half of the runs lie in the brackets), 15 runs each:

| Said | Model | low | medium | high | xhigh | max |
|---|---|---|---|---|---|---|
| “Wait, how far are you?” | Opus 5.6 | 1.5 s (1.4 to 1.6) | 1.5 s (1.4 to 2.1) | 2.2 s (1.9 to 2.3) | 2.5 s (2.2 to 2.6) | 5.3 s (4.1 to 6.4) |
| “Wait, how far are you?” | Sonnet 5.6 | 1.2 s (1.2 to 1.7) | 2.0 s (1.3 to 2.2) | 2.5 s (1.9 to 2.7) | 2.6 s (2.5 to 3.2) | 6.5 s (4.5 to 7.3) |
| “Wait, how far are you?” | Haiku 5.5 | 1.4 s (1.0 to 1.9) | 1.9 s (1.9 to 18.5) | 2.2 s (2.0 to 3.2) | 3.0 s (2.2 to 4.0) | 10.2 s (7.9 to 16.1) |
| “Leave that” | Opus 5.6 | 1.3 s (1.2 to 1.4) | 1.3 s (1.3 to 1.4) | 1.3 s (1.3 to 1.4) | 1.6 s (1.3 to 1.8) | 2.1 s (1.9 to 2.6) |
| “Leave that” | Sonnet 5.6 | 1.1 s (1.0 to 1.1) | 1.0 s (1.0 to 1.1) | 1.5 s (1.3 to 1.8) | 2.0 s (1.8 to 2.1) | 3.5 s (3.3 to 4.2) |
| “Leave that” | Haiku 5.5 | 1.3 s (1.0 to 1.4) | 1.4 s (1.3 to 1.5) | 1.4 s (1.3 to 1.6) | 1.8 s (1.6 to 1.9) | 3.7 s (3.2 to 4.8) |

May the three ways be put together? The model's own time against the plugin, median over pairs:

| | Key | Escape |
|---|---|---|
| all | -0.07 s (-0.18 to +0.02) | -0.21 s (-0.39 to -0.05) |
| opus | -0.07 s (-0.22 to +0.08) | -0.10 s (-0.39 to +0.02) |
| sonnet | -0.00 s (-0.29 to +0.08) | -0.38 s (-0.66 to -0.02) |
| haiku | -0.23 s (-0.48 to +0.01) | -0.24 s (-0.59 to +0.06) |
| low | -0.06 s (-0.13 to +0.12) | -0.12 s (-0.31 to -0.01) |
| medium | +0.06 s (-0.17 to +0.13) | -0.01 s (-0.23 to +0.07) |
| high | -0.31 s (-0.55 to -0.01) | -0.34 s (-0.70 to +0.02) |
| xhigh | -0.12 s (-0.42 to +0.14) | -0.36 s (-0.45 to +0.04) |
| max | -0.22 s (-1.37 to +0.36) | -0.63 s (-1.07 to +0.08) |
| how far | -0.17 s (-0.37 to +0.09) | -0.33 s (-0.60 to +0.02) |
| leave | -0.04 s (-0.09 to +0.02) | -0.18 s (-0.34 to -0.02) |

## How much of the wait comes from the way in?

*Description only, asked for after the results were seen. From `kit/budget_map.py --contribution`. Median over the runs of a field: seconds of the way in, divided by the whole wait.*

| Way in | Said | Seconds | low | medium | high | xhigh | max |
|---|---|---|---|---|---|---|---|
| Plugin | A question: “Wait, how far are you?” | 0.38 s | 18 % | 19 % | 13 % | 10 % | 6 % |
| Plugin | An order: “Leave that” | 0.36 s | 25 % | 23 % | 19 % | 15 % | 10 % |
| Key | A question: “Wait, how far are you?” | 1.04 s | 40 % | 35 % | 32 % | 29 % | 14 % |
| Key | An order: “Leave that” | 1.04 s | 46 % | 44 % | 43 % | 37 % | 23 % |
| Escape | A question: “Wait, how far are you?” | 1.46 s | 55 % | 49 % | 40 % | 35 % | 18 % |
| Escape | An order: “Leave that” | 1.46 s | 58 % | 52 % | 52 % | 47 % | 32 % |

Does the thinking level change the way in? Median seconds of the way in by level, rank correlation with the level, and how often shuffled levels give one as strong:

| Way in | low | medium | high | xhigh | max | Rank correlation | p (not corrected) |
|---|---|---|---|---|---|---|---|
| Plugin | 0.38 | 0.39 | 0.35 | 0.33 | 0.37 | -0.05 | 0.54 |
| Key | 1.02 | 1.06 | 1.05 | 1.02 | 1.03 | -0.05 | 0.54 |
| Escape | 1.45 | 1.46 | 1.45 | 1.46 | 1.47 | +0.06 | 0.45 |

Range over all runs: plugin 0.18 to 0.64 s, key 0.88 to 1.28 s, Escape 1.34 to 1.63 s (150 runs each).

## What does the interruption itself cost?

*Description only, planned as the comparison with the runs without interruption. From `kit/lost.py`.*

![The whole sum against the time after the interruption](../gallery/what-an-interruption-costs.svg)

| Model | Level | Whole sum, never interrupted (median) | From the first word after the interruption to the number (median) | Runs that went on | of them stopped by us while still working |
|---|---|---|---|---|---|
| Opus 5.6 | low | 10.3 s | 11.0 s | 15 | 0 |
| Opus 5.6 | medium | 11.5 s | 11.9 s | 15 | 0 |
| Opus 5.6 | high | 14.5 s | 14.0 s | 15 | 0 |
| Opus 5.6 | xhigh | 16.3 s | 19.2 s | 15 | 0 |
| Opus 5.6 | max | 38.5 s | longer than we waited | 15 | 15 |
| Sonnet 5.6 | low | 5.1 s | 6.2 s | 15 | 0 |
| Sonnet 5.6 | medium | 5.7 s | 7.7 s | 15 | 0 |
| Sonnet 5.6 | high | 8.8 s | 10.0 s | 15 | 0 |
| Sonnet 5.6 | xhigh | 10.9 s | 14.5 s | 15 | 0 |
| Sonnet 5.6 | max | 21.5 s | longer than we waited | 14 | 11 |
| Haiku 5.5 | low | 23.8 s | 18.8 s | 11 | 1 |
| Haiku 5.5 | medium | 26.5 s | 18.6 s | 12 | 2 |
| Haiku 5.5 | high | 32.2 s | 35.2 s | 13 | 5 |
| Haiku 5.5 | xhigh | 38.1 s | longer than we waited | 11 | 7 |
| Haiku 5.5 | max | 65.1 s | longer than we waited | 7 | 7 |

## Where the seconds go

*Description only. Asked for after the results were seen, so it is not part of the plan. From `kit/split.py`.*

![Two parts: the way to the model, and the model itself](../gallery/where-the-time-goes.svg)

| Model | Way in | Runs | The way to the model | 95 % interval | The model itself | 95 % interval |
|---|---|---|---|---|---|---|
| Opus 5.6 | Key | 50 | 1.04 s | 1.02 to 1.06 | 1.68 s | 1.40 to 2.12 |
| Opus 5.6 | Escape | 50 | 1.46 s | 1.44 to 1.47 | 1.59 s | 1.43 to 1.87 |
| Opus 5.6 | Plugin | 50 | 0.37 s | 0.33 to 0.41 | 1.97 s | 1.50 to 2.22 |
| Sonnet 5.6 | Key | 50 | 1.02 s | 1.00 to 1.05 | 1.97 s | 1.56 to 2.47 |
| Sonnet 5.6 | Escape | 50 | 1.46 s | 1.42 to 1.48 | 1.60 s | 1.27 to 2.09 |
| Sonnet 5.6 | Plugin | 50 | 0.37 s | 0.33 to 0.44 | 2.12 s | 1.90 to 2.52 |
| Haiku 5.5 | Key | 50 | 1.04 s | 1.01 to 1.06 | 1.74 s | 1.49 to 1.97 |
| Haiku 5.5 | Escape | 50 | 1.44 s | 1.42 to 1.48 | 1.86 s | 1.45 to 3.02 |
| Haiku 5.5 | Plugin | 50 | 0.39 s | 0.35 to 0.43 | 2.03 s | 1.76 to 3.36 |

The same runs by thinking level:

![The same two parts by thinking level](../gallery/where-the-time-goes-levels.svg)

| Model | Thinking level | Runs | The way to the model | 95 % interval | The model itself | 95 % interval |
|---|---|---|---|---|---|---|
| Opus 5.6 | low | 30 | 1.03 s | 0.52 to 1.36 | 1.38 s | 1.34 to 1.48 |
| Opus 5.6 | medium | 30 | 1.06 s | 0.51 to 1.35 | 1.43 s | 1.39 to 1.51 |
| Opus 5.6 | high | 30 | 1.06 s | 0.52 to 1.34 | 1.83 s | 1.32 to 2.17 |
| Opus 5.6 | xhigh | 30 | 1.03 s | 0.63 to 1.38 | 2.05 s | 1.67 to 2.45 |
| Opus 5.6 | max | 30 | 1.05 s | 0.46 to 1.41 | 3.70 s | 2.33 to 4.32 |
| Sonnet 5.6 | low | 30 | 1.02 s | 0.57 to 1.36 | 1.13 s | 1.07 to 1.21 |
| Sonnet 5.6 | medium | 30 | 1.02 s | 0.56 to 1.34 | 1.18 s | 1.07 to 1.58 |
| Sonnet 5.6 | high | 30 | 1.04 s | 0.46 to 1.36 | 1.90 s | 1.48 to 2.19 |
| Sonnet 5.6 | xhigh | 30 | 1.02 s | 0.44 to 1.34 | 2.45 s | 2.06 to 2.56 |
| Sonnet 5.6 | max | 30 | 1.02 s | 0.64 to 1.37 | 4.32 s | 3.91 to 5.16 |
| Haiku 5.5 | low | 30 | 1.02 s | 0.46 to 1.35 | 1.34 s | 1.08 to 1.43 |
| Haiku 5.5 | medium | 30 | 1.06 s | 0.56 to 1.34 | 1.54 s | 1.44 to 1.89 |
| Haiku 5.5 | high | 30 | 1.04 s | 0.50 to 1.38 | 1.70 s | 1.50 to 2.10 |
| Haiku 5.5 | xhigh | 30 | 1.02 s | 0.62 to 1.34 | 2.11 s | 1.79 to 2.88 |
| Haiku 5.5 | max | 30 | 1.03 s | 0.58 to 1.36 | 5.89 s | 4.03 to 9.32 |

### Every run, without our typing

The clock starts when the model gets the question. Middle values: key 1.8 s, Escape 1.6 s, plugin 2.0 s.

![Every run on an even scale, our typing taken out](../gallery/even-seconds-adjusted.svg)

The same on a stretched scale, with every run our rule did not expect as a red cross: [all-runs-adjusted.svg](../gallery/all-runs-adjusted.svg), and from the first key [all-runs.svg](../gallery/all-runs.svg).

## The two short series

*29 December 2026, 21:28 to 21:44. From `kit/short_series.py`, as planned: description only.*

- **Corrected on the same evening.** Our program looked for "56" and also found it inside the big number. 15 of the 120 times (thinking, with Enter, the gentle plugin and the monitor) were read again from the session logs. The first reading stays in `results/ways.jsonl` as `first_reading`; `kit/ways.py` is mended.
- **"Thinking" is not the same here as in the 450 runs.** The agent had said nothing yet. So Escape put the old task into the new message in all five runs.
- **With the key and Escape the agent did the whole old sum first** and then answered both together. With the hard plugin it answered at once and left the old sum lying. In the 450 runs the message said that somebody had cut in; here it did not. That may be the reason; we did not test it.

### Every way in

120 runs made, 120 count. Median seconds until the answer (fastest to slowest), 5 runs each.

| Way in | idle | think | command | write |
|---|---|---|---|---|
| key | 1.4 (1.3 to 1.7), n=5 | 14.5 (13.0 to 16.1), n=5 | 3.8 (2.8 to 4.1), n=5 | 1.7 (1.7 to 1.8), n=5 |
| escape | 2.3 (2.2 to 2.6), n=5 | 14.9 (12.1 to 18.2), n=5 | 2.0 (1.9 to 2.4), n=5 | 2.1 (2.0 to 2.1), n=5 |
| plugin | 1.2 (1.1 to 1.4), n=5 | 1.1 (1.0 to 2.3), n=5 | 1.3 (1.2 to 1.8), n=5 | 1.3 (1.1 to 1.4), n=5 |
| plugin-gentle | 1.2 (1.2 to 1.6), n=5 | 6.1 (4.5 to 9.8), n=5 | 19.9 (19.6 to 20.4), n=5 | 9.8 (9.2 to 10.5), n=5 |
| enter | 1.6 (1.4 to 1.7), n=5 | 5.6 (4.7 to 7.1), n=5 | 3.7 (3.6 to 3.8), n=5 | 9.6 (9.1 to 10.8), n=5 |
| monitor | 2.0 (1.8 to 2.3), n=5 | 6.2 (4.8 to 9.4), n=5 | 19.4 (19.4 to 19.7), n=5 | 10.6 (10.5 to 10.9), n=5 |

Task repeated after the interruption:  {('escape', 'think'): 5}

### The same sum without an interruption

| Model | Level | Runs | Right | Seconds calculated (median) | fastest to slowest |
|---|---|---|---|---|---|
| opus | low | 5 | 5 | 10.3 | 8.9 to 11.7 |
| opus | medium | 5 | 5 | 11.5 | 9.4 to 13.2 |
| opus | high | 5 | 5 | 14.5 | 13.0 to 16.1 |
| opus | xhigh | 5 | 5 | 16.3 | 15.5 to 17.9 |
| opus | max | 5 | 5 | 38.5 | 31.0 to 43.1 |
| sonnet | low | 5 | 5 | 5.1 | 4.3 to 6.1 |
| sonnet | medium | 5 | 5 | 5.7 | 4.6 to 7.6 |
| sonnet | high | 5 | 5 | 8.8 | 8.5 to 10.6 |
| sonnet | xhigh | 5 | 5 | 10.9 | 9.3 to 11.8 |
| sonnet | max | 5 | 5 | 21.5 | 16.8 to 22.6 |
| haiku | low | 5 | 5 | 23.8 | 14.8 to 31.2 |
| haiku | medium | 5 | 5 | 26.5 | 24.0 to 30.2 |
| haiku | high | 5 | 5 | 32.2 | 21.7 to 38.7 |
| haiku | xhigh | 5 | 5 | 38.1 | 36.9 to 43.1 |
| haiku | max | 5 | 5 | 65.1 | 53.0 to 75.2 |
