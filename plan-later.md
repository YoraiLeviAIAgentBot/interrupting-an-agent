# Plan: is the thought lost, or does the model only find its way back slowly?

*Written on 29 December 2026 before the first of these runs. Not run yet. The question came up when we read the results: in all earlier runs we interrupted after about four seconds.*

**The gap.** After "Wait, how far are you?" the model needs about as long as for the whole sum. Two things could explain that:

- **Lost:** it starts again from the beginning.
- **Kept, but slow to return:** it keeps its four seconds of work, and loses about four seconds by coming back to it.

With one moment of interruption nobody can tell these two apart.

**The test.** Opus 5.6, level xhigh, because its whole sum takes about 16 seconds, long enough to interrupt late. Plugin: hard, "Wait, how far are you?". We interrupt after 2, 4, 8 and 12 seconds of calculating, and once not at all. Five blocks, each condition once per block, in random order: 25 runs.

**What we measure.** The rest: from its first word after the question to the final number.

**What each explanation predicts.**

| Interrupted after | Rest, if lost | Rest, if kept with a fixed way back |
|---|---|---|
| 2 s | the whole sum | R |
| 4 s | the whole sum | R - 2 s |
| 8 s | the whole sum | R - 6 s |
| 12 s | the whole sum | R - 10 s |

**How we decide.** The slope of the rest against the moment of the interruption (each run with its real moment, Theil-Sen median slope). Lost: about 0. Kept: about -1. We give a 95 % interval by drawing whole blocks again 10,000 times. "Lost" only if the interval contains 0 and not -1. "Kept" only if it contains -1 and not 0. If it contains neither, part of the thought was kept. If it contains both, we can't tell. We don't add runs after looking.

**What counts.** As in the main series. A run without a final number within 60 seconds after its first word counts as slower than all others. A run that has finished before the interruption does not count and is made again, at most three times; we report how many. At 12 seconds this can favour slow runs, so we also give the result without the 12-second runs.

**Also looked at, as description only:** the number of tokens written after the interruption, from the session logs.

**What it can show.** One case: Opus at xhigh, Plugin: hard, this sum. Not agents in general.
