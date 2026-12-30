# Plan: kept or lost, and how long do the soft ways wait?

*In this copy only the names of helpers were made neutral, after the runs. Other later changes are marked in the text.*

*Second version, 29 December 2026, written before any of these runs. Nothing has run. Two other agents checked the first version; what they found is worked in. It replaces [plan-later.md](plan-later.md).*

## Two questions

- **A. Kept or lost?** When somebody cuts into a thought with a question, does the work done before still save time afterwards, or does the whole sum take as long as from the start?
- **B. The soft ways.** How long do you wait with Steering, Plugin: gentle and Monitor, compared with the three hard ways, at every model and thinking level?

## The goal, made sharper on 30 December

The result is **a picture that you understand just by looking, not an interactive one**: for every model, thinking level and way in (90 combinations) two costs, how long you wait for the first word, and how much later the work is finished. It exists already with the old runs ([the picture](gallery/who-pays.svg), numbers from [kit/costs.py](kit/costs.py)); missing and estimated numbers are marked.

That changes how many runs are needed. 360 was checked for question A only. For one bar of the chart (95 %, calculated for the spread of the trial, 0.14; Haiku worse):

| Runs | One bar is right to | Smallest step between two levels seen 4 times out of 5 |
|---|---|---|
| 360 | about 15 % | 32 % |
| 720 | about 10 % | 22 % |
| 1,440 | about 7 % | 15 % |

Proposed: 360, look, then the second 360 where bars that matter for a choice still overlap; the rule for that is written before the first run. Each model is calculated on its own. As small extra rounds, not mixed in: cutting in while it speaks or runs a command, a second interruption, an agent with a long history.

## The choices, and the rule behind each

| Choice | What we do | The rule | Source |
|---|---|---|---|
| 1. Question first | A and B, and the effects they need, are written down before the runs | A computer-made design is "model dependent": only as good as the effects written down | [NIST 5.5.2.1](https://www.itl.nist.gov/div898/handbook/pri/section5/pri521.htm) |
| 2. Change everything together | six factors change from run to run | "each main effect is estimated using all subjects" | [Collins, Dziak, Li 2009](https://pmc.ncbi.nlm.nih.gov/articles/PMC2796056/) |
| 3. Several sums and wordings | eight sums, three wordings, drawn by lot | "omitted variance from prompt and judge choices does not shrink with" more items | [Messing 2026, preprint](https://arxiv.org/html/2604.11581v3) |
| 4. Moment as a share | 1/8, 1/4, 1/2, 3/4 of the usual whole sum, not fixed seconds | "sliding levels": when the sensible values of one factor depend on another, let them slide with it. Our reason: 4 s is most of the sum for Sonnet at low (5.1 s), a tenth for Opus at max (38.5 s) | [Cheng, Wu, Huwang 2006](https://arxiv.org/pdf/math/0702862) (abstract and introduction read) |
| 5. Which effects stay apart | every factor, every pair, and three named groups of three | Resolution V, and more where our questions need it | [NIST 5.3.3.4.4](https://www.itl.nist.gov/div898/handbook/pri/section3/pri3344.htm) |
| 6. Which combinations run | 360 of 1,440, chosen by a program (D-optimal) | "D-optimal designs are often used when classical designs do not apply" | [NIST 5.5.2.1](https://www.itl.nist.gov/div898/handbook/pri/section5/pri521.htm) |
| 7. Order | mixed, in blocks | the order "potentially alters conclusions in 72% of cases" (server benchmarks) | [Duplyakin and others 2023](https://www.usenix.org/conference/atc23/presentation/duplyakin) |
| 8. Rounds | four, with a stop after the second | "it is more common to perform two or three, or maybe more, experiments before a complete answer is attained" | [NIST 5.1.3](https://www.itl.nist.gov/div898/handbook/pri/section1/pri13.htm) |

## What changes from run to run

| Factor | Versions |
|---|---|
| Model | Opus, Sonnet, Haiku |
| Thinking level | low, medium, high, xhigh, max |
| Way in | hard: Plugin: hard, Steering: send now, Escape, then send. Soft: Steering, Plugin: gentle, Monitor |
| Moment | after 1/8, 1/4, 1/2 or 3/4 of the usual whole sum of this model and level |
| Text around the words | with "answer them first, at once", or bare |
| Question | about the work ("what is the first number in your sum?"), or not ("what is 7 times 8?") |

3 x 5 x 6 x 4 x 2 x 2 = 1,440 combinations.

"How far are you?" is not used any more: asked softly, it comes after the sum, and the answer is only "finished". So hard and soft would not get the same question.

**Always the same:** the agent first says "I am starting" (otherwise Escape puts the task back), and the task itself says that every answer to a person goes through `say.sh`. So the clock stops at the same point in every run.

## The formula: 136 unknowns

One mean; 16 for the single factors; 100 for all pairs; 5 for text, question and way together (bare text with Steering: send now gave 14.5 seconds); 8 for hard or soft, model and level together (question B asks for exactly that); 6 for moment, hard or soft, and model or level together (question A, answered for each model).

The chosen 360 are in [plan-design.json](plan-design.json): 23 to 25 runs for each model and level, 59 to 61 for each way in, 87 to 94 for each moment, no combination twice. Sharpness: 98 % of a design in which all combinations run equally often, per run.

**In words:** wait = typical wait x model x level x way in x moment x text x question x corrections for what acts together. Calculated with logarithms, so that factors multiply. Two examples from runs that exist: [gallery/formula.svg](gallery/formula.svg), made by [kit/formula_picture.py](kit/formula_picture.py). That is for question B. For question A it is a straight line, not a multiplication: the time from the cut to the final number, as a share of the whole sum, against the moment of the cut. The same factors and corrections are added there, not multiplied.

## Rounds

| Round | Runs | Why |
|---|---|---|
| 1. Trial | 36 | 24 runs with everything else held still (Opus, medium, Plugin: hard, one moment): eight sums x three wordings, to see how much those differ. 12 more: do all six ways work? |
| 2. Nobody cuts in | 60 | Four sums for each model and level. Only then does the program know where a quarter of the sum is |
| **Stop** | | We look. Then the number for round 3 is fixed once, and no runs are added afterwards |
| 3. Main round | 375 | the 360, in mixed order, and 15 more where nobody cuts in, to see whether the evening drifts |
| 4. Is the formula right? | 40 | 20 combinations that never ran, twice each |

Together 511, about 60 to 70 minutes by our estimate, five at a time (our 75 undisturbed runs took 7.3 minutes); longer if many Haiku runs never finish. The first two rounds are 96 runs, about 10 minutes.

**Is 360 enough?** The slope for question A would be known to within about (95 %, calculated from the spread of our 75 undisturbed runs):

| Spread, compared with the 75 runs | Opus | Sonnet | Haiku |
|---|---|---|---|
| the same | 0.11 | 0.14 | 0.19 |
| one and a half times | 0.16 | 0.20 | 0.28 |
| twice | 0.21 | 0.27 | 0.38 |

Our borders below need about 0.2. So: up to one and a half times, 360 is enough for Opus and Sonnet. At twice, we take 480. For Haiku the answer may stay "we can't tell". For the waiting times, differences of 8 to 14 % between the versions of a factor would show.

## The small part: four tasks, and how it is compared (written before it runs)

**Changed on 30 December, before the first run:** instead of eight sums we take four different long tasks ([kit/tasks.py](kit/tasks.py)): the multiplication of the first series, a walk of 40 steps on a grid, a seating puzzle, the shortest route through seven towns. Each has one right answer, calculated by a program. What we find then holds for more than multiplying. The question about the work is now "What are you working on?", because it fits every task, before and after. Where this plan says "sum", read "task". Before the main round, the kind of task becomes a seventh factor, and the 360 combinations are chosen anew.

The rules are in [kit/compare_trial.py](kit/compare_trial.py), tested with invented numbers; [the picture with the old runs in it](gallery/trial-empty.svg) waits.

- **24 runs** (Opus, medium, Plugin: hard, after four seconds; 4 tasks x 3 wordings x 2). A task with fewer than 5 of 6 right results goes out, and so does one whose own times are wild (spread above 0.28). If more than one goes out: no answer, other tasks first.
- **What decides 360 or 480** is the spread left within a task and a wording: standard deviation of the logarithm of the seconds from the cut to the result. Up to 0.14: 360. Up to 0.19: 480. Above: neither. (The old runs had 0.094, from 60 runs of Opus.)
- **12 runs, all six ways twice** (once with text and the question about the work, Opus medium; once bare and "7 times 8", Sonnet high): did the words arrive, did it answer, did the right result come? One no: mend the program, repeat that way.
- **60 runs without a cut:** every task once at every model and level. Usual time = (model and level) x (task), calculated from all 60 together. If that doesn't fit, more undisturbed runs come first. A task that takes less than about 8 seconds at Opus medium has no usable quarter and goes out.

### What came out (30 December, 00:11 to 00:22)

Files: [results/small.jsonl](results/small.jsonl) (clock mended by [kit/clock.py](kit/clock.py)), [results/small-raw.jsonl](results/small-raw.jsonl) (untouched), [recordings/small-part](recordings/small-part). Ten more runs were only to try things out (six ways, then the length of two tasks): [results/small-tryouts.jsonl](results/small-tryouts.jsonl), not counted. After them the walk went from 40 to 140 steps and the puzzle from seven to eight people, because both took only four seconds.

- 96 of 96 count, all with the right result. [kit/verify.py](kit/verify.py) read every log and recording again: all times agree; two runs looked at say.sh with `cat` before they started, which is harmless. A second program by another agent agrees to 0.05 s. Twelve recordings drawn by lot and judged blind: 12 of 12 agree.
- Spread left: 0.132 (0.139 if each wording is taken within its task). By the rule 360, narrowly: 24 runs place it only between about 0.10 and 0.23.
- All six ways work. One answer of twelve (Steering, bare question, Sonnet high) was written and not spoken.
- Usual time = (model and level) x (task) does NOT fit: 0.355, or 0.226 without one run (Haiku, max, walk) that had written 17,290 tokens before "I am starting". Leaving that run out was decided after seeing it.
- **A hole in the setup, closed:** the agent was asked to say "I am starting" before it thinks, but the task stood in the same message. Now the first message names only the command; [the command](kit/series.py) says the words and then hands over the task, which exists nowhere before. The clock starts when the task appears in the log. Counted for the first series with [kit/early.py](kit/early.py), 529 logs: Opus and Sonnet at most 87 tokens before the start (the command itself); Haiku over 300 tokens in 39 of 175 runs, 32 of them at max, at most 1,073 (6.2 s), where a whole sum takes more than 15,000. Haiku's undisturbed times at max may be a few seconds too short.
- **Also equal now:** the walk and the puzzle had reached the model marked as pasted text, the two others had not. With the new start the first message is short and the same for all.
- **Proposed, after seeing the data:** the seating puzzle goes out, because thinking longer hardly makes it longer (Opus 13.0 s at low, 12.8 s at max); without it 0.174 fits. With the new start the 60 undisturbed times can't be used any more: 3 tasks x 15 cells x 2 = 90 new undisturbed runs, after one try-out for each model. Their pairs also give the spread anew, for all models: up to 0.14 for Opus and Sonnet together: 360; up to 0.19: 480; above: find out why first. Then stop. In the analysis of question A each cell gets its own unknown time, estimated from its undisturbed and its cut runs together. The kind of task is spread evenly over the 360, not drawn by lot. None of this has run.

### Rules for the 90 runs (30 December; first version 00:41, changed at 00:48 while the runs were going on)

The first version was ours; the second agent that checks us sharpened it. When it was changed, about 60 of the 90 had ended. The second agent had sent its rules at 00:41 and saw the times of 41 runs at 00:46, while mending its own counting program; it changed no rule after that. We had seen single lines of the log go past, and had compared nothing.

1. **Clean runs.** Up to 4 of the 90 may be wrong or without a result: we go on and name them. 5 or more, or both runs of one combination: stop.
2. **Spread** between the two runs of a pair (same model, level and task; logarithms), for each model. Opus and Sonnet: up to 0.19 we go on; up to 0.25 we go on, but the wider ranges go on the page first; above: stop. Haiku: up to 0.35.
3. **Usual time** = level x task, if what is left over is at most 0.19 (Haiku 0.35). Otherwise the middle of the two runs of that combination. No task goes out any more.
4. **A moment earlier than one second** after the start is replaced by the next later one that the plan doesn't have yet.
5. **Finished before the cut** is a result: counted, never run again. If it is more than one in ten at 3/4 for a model, its verdict stands only if the line without the 3/4 runs doesn't point the other way.
6. **Technical failures** are run again, and every attempt is kept. More than 5 %: stop and look.

7. **Learnt in the big round:** after every change of the measuring program, one interrupted run for each way in and each model is read in the log before a round starts. We had tried only three undisturbed ones, and five faults of ours showed up in the first 78 attempts (an announcement taken for the result, a cut waiting for a late log line, the same when the result was already there, words arriving in the middle of a turn, a right answer behind another number). All were mended, the runs they spoiled are repeated, every attempt is kept.

A second 360 would be a second stage, not a patch: decided by how wide the ranges are, never by which bars differ, all 360 or none, and nobody has agreed to it yet.

## How we decide

**A.** The measure, for every run: from the cut to the final number, divided by the usual whole sum of this model and level. We look at how it changes with the moment, for the three hard ways, for each model on its own.

**The moment is the measured one, not the planned one:** the share of the sum that was done when the thought really stopped. At Sonnet low an eighth is only 0.6 seconds, and Steering: send now needs about a second to stop the thought.

- **Mostly lost:** always about a whole task, whenever we cut in. Slope 0. We say it only if the whole 95 % interval lies above -0.4: at least 60 % of the time before the cut is gone.
- **Mostly kept:** the later we cut in, the less is left. Slope -1. Only if the whole interval lies below -0.6.
- **Everything else:** we can't tell. It can also mean that some runs kept it and some lost it, so we show every run as a dot.
- **"Mostly kept" needs one thing more** (added at 00:48, before the main round): of the runs cut in at 3/4, at most one in five may have needed more than 0.7 of the usual time between its first word and the result. Without it, invented runs of which half kept and half lost the thread were called "mostly kept" in up to 11 of 100 rounds; with it in at most 2.

The borders are our own judgement, fixed before the main round. (The first version had -0.25 and -0.75 and "partly". Tried with invented runs whose truth is known, it recognised Sonnet only every second time at one and a half times the old spread. With -0.4 and -0.6 and 60 hard runs per model it recognises, for lost / kept: Opus 98 / 100 %, Sonnet 90 / 88 %, Haiku 68 / 44 %.) [kit/compare_main.py](kit/compare_main.py) is written and tested with [invented numbers](gallery/main-try.svg).

**Control:** with the soft ways the sum is finished first, so they must show a slope of about -1. That proves that the clock and the moments are right. It does not prove that we would recognise a kept thought after a hard cut.

**What it can't show:** what the model remembers. Only whether the work done before saves time.

**B.** The time from cutting in to the first word, for each way, model and level, out of the formula, with its interval, and always with the moment it belongs to, for example "cut in at half".

## Runs that don't fit

- **Finished before we cut in:** counted for each moment, not replaced. Mostly the quick runs finish early; replacing them would leave the slow ones and push the result towards "lost". ~~Question A is calculated a second time without the three-quarter runs. If the verdict changes: we can't tell.~~ (Struck out on 30 December, 02:30, after the big round: it contradicts rule 5 of the 90 runs, written at 00:49. Both are older than the big round. We follow rule 5. By this older sentence all three models would be "can't tell", because without the 3/4 runs the ranges get wide.)
- **Finished between the cut and the stop** (hard ways, short sums): counted like "finished before we cut in". Otherwise it would look like "kept".
- **Answered, but no final number:** we watch for twice the usual whole sum plus 30 seconds. Still calculating then: "longer than". Gave the sum up: a result of its own, counted for each model and way, not in the slope.
- **A wrong or rough number** doesn't count as finished; otherwise a quick guess would look like "kept".
- **No answer at all:** kept as "longer than", never dropped.

## Is the formula right?

The forecasts for the 20 combinations are written down before they run.

Pass mark for round 4, fixed now: the typical miss of the forecast is at most one and a half times the typical difference between two real runs of the same combination. If it fails, we show only what was measured.

## What the program must learn first

- Cut in after a share of the sum; know eight sums and their right results, and three wordings.
- Wait for a soft message as long as the sum takes. Today it gives up after 8 seconds.
- Go on watching after the final number, because with a soft way the answer comes after it.
- Watch for twice the whole sum plus 30 seconds. Today it is 75 seconds.
- Start the Monitor before the task, and note when the thought really stopped.

## Limits

One kind of task: a long multiplication in the head. One evening. Groups of three factors that are not named above can't be seen; a strong one would look like a pair.

8. **Learnt after the big round:** before the data come in, go through every rule of this plan and name the line of the program that carries it out. One rule had no such line, and it decided a verdict.

### After the big round (30 December, from 02:22)

- **375 of 375 jobs, 380 attempts.** Five technical repeats (1.3 %). Two other agents counted again from the raw logs, each with its own program: no difference.
- **A rule we had forgotten in the program.** "Finished between the cut and the stop" (above, written on 29 December at 23:51) was not built into the comparison. One run is such a case: main-opus-high-key-walk-0.75-0-other-1-0. We cut in after 8.98 s, the result came 0.53 s later, our words arrived 0.65 s after the cut. We noticed it only after we had seen the result. With this run counted as interrupted, Opus' slope is -0.19 (-0.43 to 0.06), "we can't tell"; by the rule it is counted as finished before, and Opus is "mostly lost". Both stand in the report.
- **The 20 forecasts** were written down and committed before this was mended, and stay as they were.
