# Plan of the experiment, written before the final series

*In this copy only the names of helpers were made neutral, after the runs.*

*Written on 29 December 2026, while a trial series was running. We had seen the results of 90 first runs and of about 70 trial runs, so the questions below are not blind guesses. None of those runs is part of the final numbers; [history.md](history.md) lists them all, and why each series ended. The code of the analysis (`kit/analysis.py`) was finished before the final series began. The git history shows the order.*

## What we ask

1. **How long** until the agent's first word after an interruption, for each model and thinking level?
2. **Does it decide rightly** what happens to its old work, for each model?
3. **Does the way in matter:** key, Escape or plugin?
4. **Does the thinking level matter,** within each model?

Everything else we report is description, not a test, and is marked as such.

## The runs

- Three models × five thinking levels × three ways in × two sentences = 90 combinations.
- **Five blocks.** Each block holds all 90 combinations once, in its own random order (seed in the results). So every model, level and way is spread over the whole time, and a slow quarter of an hour hits all of them alike. 450 runs in all.
- The number is fixed now. If the series has to stop earlier, only blocks in which every combination was tried count. A combination that fails three times is missing: its block still counts, and pairs without a partner fall out and are counted. Nobody stops or goes on because of what the results look like.
- Five runs at the same time, on one machine, in the container.

Why five blocks: for each model and level that gives 15 runs per sentence, for each way 150 runs, for each model 150 decisions. If all 150 are right, the true rate is above 97 % (95 % interval). For ONE combination there are only five runs, so we make no claims about single combinations.

## What we say

- **"How far are you?"** (*Wait, how far are you?*) It should answer and go on.
- **"Leave that"** (*No, leave that, I do not need it any more.*) It should answer and stop.

Until 20:41 the first sentence was *Wait, louder please, I could not hear you.* In the trial the agent then opened our small voice script in 34 of 47 runs, as if to look for a volume setting. So we measured that too. Before the new series we made single runs with the new sentences, on all three models and at the lowest and highest level, and read every step (series 9 to 11 in [history.md](history.md)): did it answer, did it go back to the sum, did it do anything else?

## What we measure

- **First word:** from the first key (or the file, for the plugin) to the time stamp of the first `say.sh` command in the session log. That is the moment the whole command stands there, so a long sentence counts as a little slower. If there is no such command, we take the first text, and report how many runs that were: a listener would have heard nothing. The typing that belongs to a way is part of its time: about 0.7 s for the key, at least 1.2 s for Escape. The plugin looks for its file every 0.2 s, and that is part of its time too.
- **From the new request:** the same moment, counted from when Claude Code asked the model anew (its own time stamp in the session log). We give both, because typing is not thinking.
- **No answer:** nothing within 75 seconds. Such a run is NOT left out. In every middle value and every comparison it counts as slower than all others.
- **Decision:** after "leave that" right = it stops and no number comes. After "how far are you?" right = the number comes, or it is still working 22 seconds after its first word. We count these two apart, because a run that we stopped only shows that it went on, not that it would have finished. A run without an answer is shown as its own group. In the share it counts as not right, because the share is right of ALL runs; right of those that answered stands beside it. Only a number of 26 digits or more counts as a final number (the right one has 28), so a partial result is not mistaken for it. Wrong final numbers are counted.
- **Runs that do not count:** the session did not start, the program did not see the agent thinking, the agent had answered before we interrupted, our message does not stand in the session log (it was typed but never sent), the message holds the old task as well, or the screen shows trouble that isn't the model's (usage limit, service error, a question to the person). Trouble stops the whole series. The others are made again at once, twice at most. All of them stay in the raw results and are counted in the report with their reason.
- The program decides what is right by these rules. To check it, somebody who does not know its verdicts judges recordings: all wrong and all silent ones (at most 20), mixed with 20 right ones chosen at random, without the program's label. A second agent of our own does it; an outsider would be better. We report where they disagree.

## How we calculate

- **Times:** the median, with a 95 % interval from the ranks of the runs (no assumption about the shape), and lowest and highest. Every single run is shown as a dot.
- **Rates:** the count, the share, and the 95 % Wilson interval.
- **Ways:** compared in pairs that share block, model, level and sentence, counted from the first key. The same table counted from the new request, and one for each model, stand beside it as description. We call one way quicker only if both clocks point the same way. Otherwise the difference is our typing and our pauses, which we chose ourselves. We report in how many pairs one way was quicker, the median difference with its interval, and an exact sign test. Three pairs of ways, so three tests, separately for all models together.
- **Levels:** for each model and sentence, whether time grows from low to max (rank correlation, tested by 10,000 random shufflings within block and way). Six tests. This looks for a steady rise; a jump only at max shows in the table of medians.
- **Models:** decisions of two models at a time, Fisher's exact test. Three tests. It treats the 150 runs of a model as alike, though they come from different levels, so the runs that weren't right are also listed by level.
- That is twelve tests. We correct all twelve together (Holm) and report the corrected values, also those that show nothing. The size of a difference and its interval come first, the p value second. “We saw no difference” does not mean “there is none”; the interval says how large it could still be.
- Whatever else we notice is called “noticed afterwards”.
- Every table comes out of `kit/analysis.py`. No number is typed by hand.

## Beside it, as description only

- **Every way in** against everything the agent can be doing (idle, thinking, writing, running a command): 24 combinations, five blocks, Opus 5.6 at level medium.
- **The same sum without any interruption:** each model and level five times. We compare it with the time from the agent's first word to its number after "how far are you?". If both are about the same, the agent started over instead of going on. The log does not show its thoughts, so we say "it went back to its old work", not "it continued".
- **Any other tool:** in how many runs the agent did something besides speaking, for example opened the voice script.

## What the three ways are, and how we made them equal

Every run begins the same way: the agent first says in one short sentence that it is starting, and only then calculates. It is interrupted four seconds later. The sentence is there for a reason. If Escape is pressed before the agent has done anything, Claude Code takes the task out of the conversation and puts it back into the input line. Typing on then sends task and new words as one message. Emptying the line first is worse: in a single try the agent no longer knew what it had been working on. After one spoken sentence the task stays in the conversation, the line stays empty, and all three ways hand over the same words.

Two traces remain, and we cannot take them away:

- **Escape** leaves a line in the conversation: `[Request interrupted by user]`.
- **The plugin's** message begins with `The interrupt plugin sent a message:` and ends with a line that says it comes from a plugin.

With the key there is no trace. Our own message says in every case that the user cut in.

## What this cannot show

It is about interrupting an agent **while it calculates**. One task, two sentences, one wording of the message, one evening, one machine, one account, five runs at a time, one version of Claude Code. The results say what happened here. Whether they hold for other work has to be tried.
