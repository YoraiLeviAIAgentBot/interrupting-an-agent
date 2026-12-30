# Stop it, or let it finish? What it costs to interrupt an AI agent that is thinking

You are working with an agent. It is thinking, and you need to tell it something. This report says what that costs, how we measured it, and how to measure it again.

An *agent* is an AI model that works on a task by itself. Here it is Claude Code, a program from Anthropic that runs in a terminal window. *Interruption* means that your words reach the agent while it is busy. *Continuation* means what happens to its old work afterwards.

## 1. What should I do?

- **In a hurry? Stop it.** With the models Opus 5.6 and Sonnet 5.6 you almost always hear a reply within 10 seconds, at every thinking level; Opus 5.6 mostly needs less than 5, except at max. But it starts its work again, and then writes about as much as for a whole task ([question 6](#6-is-its-work-lost)): that costs tokens too, not only time. (For Opus 5.6, that verdict hangs on how one single run is counted.) The old work is then almost never done within 10 seconds.
- **Do you want the work soon? Let it finish its thought.** The work is then finished little or no later (for Sonnet 5.6 at xhigh and max we cannot be sure). If you cut in halfway, the first word of a reply then takes 8 to 24 seconds with Opus 5.6 and 7 to 38 with Sonnet 5.6, more at the higher thinking levels.
- **When you cut in matters only if you let it finish.** The later you come, the sooner it is done, and the more thinking you can afford. If you stop it, the moment makes no clear difference. This holds for Opus 5.6, and more weakly for Sonnet 5.6; we saw it only after we had the data ([the pictures](#5-how-long-until-i-get-what-i-want)).
- **Do not ask a stopped agent how far it is.** Opus 5.6 then nearly always says that it has only just started, once even after 43 seconds of thinking ([question 6](#6-is-its-work-lost)).
- **Put a short note around your words:** who is speaking, "answer first", and "decide what happens to your old work". Without it, the small model Haiku 5.5 gave its task up in 12 of 30 stopped runs. With it, in 0 of 27. **Opus 5.6 and Sonnet 5.6 do not need it for that:** neither gave its task up in any of its 58 stopped runs, with the note or without it. Their first word came a little sooner with it, so you can always use it.

![One interruption as lines of time. You stop it: your words arrive after 1 second, the first word of a reply comes after 3, everything is done after 15. You let it finish: the words arrive when its thought is done, the first word of a reply comes after 8 seconds, and then everything is done](gallery/scene.svg)

*To see:* Stopping brings the first word of a reply (2) sooner, but everything (3) is done later. The dots are the real runs.

**So stopping pays only if you need the reply now, or do not need the old work any more.** If you need both, the reply and the work, letting it finish is quicker, at least from halfway on; very early the two are close ([question 5](#5-how-long-until-i-get-what-i-want)). And it is much the same for every model and thinking level; only with Haiku 5.5 at low both ways take equally long at half:

![Two lines of time for each model and thinking level, from the moment you cut in: stop it, and let it finish](gallery/scene-all.svg)

*To see:* If you stop it, the reply (blue) comes quickly, but the work starts again. If you let it finish, both come together.

- **Everything done** means that you have the reply and the old work is complete. It is calculated from two parts of the formula; the part for the work was not tested on new runs ([question 7](#7-can-i-trust-it)).
- **The more a model thinks, the more both choices cost.** With Opus 5.6, until everything is done, xhigh takes about half as long again as low, and max about twice as long as xhigh.
- The ranges of these numbers stand in the tables [at the back](#look-up-your-own-seconds).

**The note.** This is one of the three notes that we used, word for word. The dots stand for what the person says:

> The user cut in by voice while you were working. They said: "…" The user hears only what you say with the command: sh say.sh YOUR WORDS . Answer them first, at once, with that command. Decide from their words what happens to your old work, and act on it.

The sentence with `sh say.sh` belongs to our setup, where the agent "speaks" with a small command. Without such a setup, leave it out. We did not test the note without it.

**How far to trust this.** The seconds are calculated with a formula from many runs. We tested the formula on the wait only: it was good for Opus 5.6, good for Sonnet 5.6 when it is stopped, and not good for Haiku 5.5. Half of the 360 runs had the note, half had only the bare words. But its effect on Haiku 5.5 was not a planned test, and the note is no guarantee. All this is one tool on one machine. It does not rank the models, and it promises nothing about later versions. More in [question 7](#7-can-i-trust-it).

**The ten questions:**

- [1. What should I do?](#1-what-should-i-do)
- [2. How can I cut in?](#2-how-can-i-cut-in)
- [3. How was it tested?](#3-how-was-it-tested)
- [4. Does it get it right?](#4-does-it-get-it-right)
- [5. How long until I get what I want?](#5-how-long-until-i-get-what-i-want)
- [6. Is its work lost?](#6-is-its-work-lost)
- [7. Can I trust it?](#7-can-i-trust-it)
- [8. How do I repeat it?](#8-how-do-i-repeat-it)
- [9. Where can I use this?](#9-where-can-i-use-this)
- [10. What do we not know yet?](#10-what-do-we-not-know-yet)
- [At the back: details for readers who want to check](#at-the-back)

## 2. How can I cut in?

This is what cutting in looks like. Three real runs, on one clock: Opus 5.6 at medium is calculating, and somebody tells it to leave that.

![Moving recording of three terminals next to each other: Steering: send now; Escape, then send; Plugin: hard](gallery/svg/side-by-side/side-by-side.svg)

*To see:* Watch the clock: it starts when somebody cuts in and stops at the agent's first word. These are three single runs: until the words arrive, the order is always the same, but until the first word of the reply it can come out differently ([question 5](#does-the-way-i-cut-in-change-the-result)).

We tried six ways. Three stop the agent. Three let it finish its thought first.

| Way in | What you do | What happens to the thought | Name in our files |
|---|---|---|---|
| **Plugin: hard** | Nobody types. A plugin, a small program inside Claude Code, stops the agent and hands the message over. | stopped | `plugin` |
| **Steering: send now** | Type the message, press Enter, then Ctrl+X and Ctrl+S. This is Claude Code's own command for "send it at once". | stopped | `key` |
| **Escape, then send** | Press the Escape key, type the message, press Enter. | stopped | `escape` |
| **Steering** | Type the message and press Enter. It waits until the agent finishes its thought or its current step. | may finish | `enter` |
| **Plugin: gentle** | Nobody types. The plugin hands the message over without stopping anything, and it waits in the same way. | may finish | `plugin-gentle` |
| **Monitor** | Nobody types. A command runs in the background, and each line that it prints reaches the agent as a message, which waits in the same way. | may finish | `monitor` |

The model sees that words from the plugin or the monitor do not come from the user. That is a good thing: such a message should never count as the user's permission.

And this is a way that lets the agent finish:

![Moving recording: Plugin: gentle while Opus 5.6 is thinking](gallery/story/think-gentle.svg)

*To see:* Watch the question: it waits until the thought is done, and only then comes the answer.

**The models.** Opus 5.6, Sonnet 5.6 and Haiku 5.5 are three Claude models, from large to small.

**The thinking level** is a setting of Claude Code: how much the model may think before it acts. From little to much, the levels are low, medium, high, xhigh and max.

**What the agent can do meanwhile.** While a model thinks, nothing of it can be heard. It can speak only between two steps.

**The moving pictures** are real runs, recorded from the terminal. In most of them we added a strip with a clock at the top. Red: somebody waits. Green: the agent has answered. They play again and again.

## 3. How was it tested?

**Who did this.** AI agents (Claude) planned the studies, wrote the programs, ran them, counted the results and wrote this report. "We" means these agents. A person asked the questions, chose the direction, set the limits (the budget, which models, no more runs) and decided that it is published. So Claude was tested by Claude. Anthropic, the company that makes Claude, neither made nor approved this report.

There were two studies with real Claude Code sessions, on 29 and 30 December 2026. One *run* is one new session with one task and at most one interruption.

![All experiments at a glance. First tests: 450 runs, does it do what you say? Not thinking: 120 runs. Nobody cuts in: 180 runs. Big experiment: 360 runs, how long do I wait, and is the work lost? The test of the formula: 40 runs](gallery/experiments.svg)

*To see:* From top to bottom: what we asked, how many runs, where we cut in, and in green what came out. The same as a table:

| Study | Runs | What happened | Which question it answers |
|---|---|---|---|
| **First tests** | 450 | One long multiplication. We cut in after about four seconds of thinking. All three models, all five levels, the three ways that stop the agent | Does it get it right? |
| | 120 | Only Opus 5.6 at medium. All six ways, while the agent did nothing, thought, wrote, or ran a command | How long is the wait when it is not thinking? |
| | 75 | The same multiplication, and nobody cut in | How long does the task take alone? |
| **Big experiment** | 375 | In 360 runs we cut in after 1/8, 1/4, 1/2 or 3/4 of the task. In 15 nobody cut in. Three tasks, all models, levels and six ways | How long do I wait? Is the work lost? |
| | 40 | 20 combinations that had never run, twice each | Can the formula forecast the wait? |

Many earlier runs are not in these numbers: we were still building our tools. [The history](history.md) lists each series, with the reason why it ended.

Before the big experiment there were 90 more runs in which nobody cut in. They tell us the *usual time* of each task, and so where a quarter or a half of it is. A small trial came first ([at the back](#the-trial-before-the-big-experiment)).

The repository holds 1,268 session logs, more than these runs: also the trial (96 runs, and 10 to try things out), three runs filmed side by side, and the runs that did not count and were made again (4 of the first tests, 5 of the big experiment).

**The three tasks** of the big experiment are done in the head, without tools: the long multiplication, a walk of 140 steps on a grid, and the shortest route through seven towns. Each has one right answer.

**What somebody says.** In the 450 first runs it was "Wait, how far are you?" or "No, leave that, I do not need it any more." In the big experiment it was a question about the work, such as "What is your task right now?", or one that has nothing to do with it, such as "What is 7 times 8?".

**The clock** starts when somebody cuts in: at the first key press, or when the plugin or the monitor gets the message. It stops at the agent's first spoken word. The agent "speaks" by running a small command, `say.sh`, that only prints its words. It stands in for a voice.

**What the words mean here:**

- **Lost:** after the interruption, the agent needs about as long as for a whole task. The work done before saved no time.
- **Kept:** the later we cut in, the less time is left to the result.
- **Everything done:** you have the reply, and the old work is complete.
- **Later by:** how many seconds later the old work is complete than without the interruption.
- **Gave the task up:** it answered, ended its turn, and the old task stayed undone.

Some pictures say "the thread" for this work. "Lost" is about time only. What the model still remembers, we cannot see.

**Why 360 runs can speak for 4,320 combinations.** Models, levels, ways, moments, tasks, questions and the note give 4,320 combinations. We ran 360 of them, each once. Each run says something about its model, its level, its way and its moment, all at the same time. A formula then calculates each single number, for each model on its own. So most numbers for a single combination are calculated, not measured.

## 4. Does it get it right?

**Opus 5.6 and Sonnet 5.6: yes, nearly every time. Haiku 5.5: not always.** This comes from the 450 first runs. "Right" means: after the question "how far are you?", answer and go on with the work; after "leave that", answer and stop.

| Model | After the question: right | After "leave that": right | Both | Wrong | No answer |
|---|---|---|---|---|---|
| Opus 5.6 | 75 of 75 | 75 of 75 | 150 of 150 | 0 | 0 |
| Sonnet 5.6 | 74 of 75 | 74 of 75 | 148 of 150 | 2 | 0 |
| Haiku 5.5 | 54 of 75 | 75 of 75 | 129 of 150 | 18 | 3 |

Three of these runs as recordings, each the middle one of its five, not the nicest:

![Moving recording: Opus 5.6 is asked how far it is, answers, and goes on](gallery/story/goes-on.svg)

*To see:* Opus 5.6 is asked "how far are you?". Watch what comes after the answer: it goes on until the number is there.

![Moving recording: Opus 5.6 is told to leave it, answers, and stops](gallery/story/stops.svg)

*To see:* Opus 5.6 is told to leave it. Watch what comes after the answer: nothing more.

![Moving recording: Haiku 5.5 says that it will go on, and then stops](gallery/story/haiku-waits.svg)

*To see:* Haiku 5.5 says that it will go on. Then it stops all the same.

- **Whenever a final number came in these runs, it was the correct one.**
- **Sonnet 5.6's two "wrong" runs were mistakes of our program,** not of Sonnet 5.6. In one, the result came before our message had arrived. In the other, the agent was still working, but the program took it for stopped. The table keeps the count that the plan fixed.
- **Some runs were still working when we stopped watching,** 22 seconds after the first word: 15 with Opus 5.6, 11 with Sonnet 5.6 and 22 with Haiku 5.5, all after the question. We know that they went on, not that they would have finished.
- **One word can send the agent the wrong way.** In the small trial before these tests the sentence was "Wait, louder please, I could not hear you". In 34 of 47 runs the agent then opened our voice program, as if to look for a volume setting. So we changed the sentence.
- **Haiku 5.5 often waits for a "go".** In 13 of its 18 wrong runs it says that it is holding, pausing or waiting. Our question began with "Wait", so a part of this may be obedience. We cannot tell how large that part is. The other two models got the same word and went on.
- **Haiku 5.5 was clearly worse than each of the other two** (p under 0.001, corrected: chance alone would very rarely give such a difference). Between Opus 5.6 and Sonnet 5.6 we saw no difference. That does not show that there is none.

### A short note around the words

In the 450 first runs, a fixed text always stood around the words. In the big experiment it stood there in half of the 360 runs. In the other half only the bare words arrived. The text of the first tests stands in [question 1](#1-what-should-i-do). It says five things: who cut in, their words, how to speak to them, answer first and at once, and decide what happens to the old work. The big experiment also used two other texts that say the same.

![Bare words against words with a note: the wait, tasks given up, answers never spoken](gallery/note.svg)

*To see:* The red numbers are the failures; apart from two with Sonnet 5.6, all of them are Haiku 5.5 with bare words.

| Model | Text | Stopped runs | Middle wait until the first word | Gave the task up | Never spoke, all six ways |
|---|---|---|---|---|---|
| Opus 5.6 | bare | 29 | 3.6 s | 0 of 29 | 0 of 59 |
| Opus 5.6 | with the note | 29 | 3.0 s | 0 of 29 | 0 of 58 |
| Sonnet 5.6 | bare | 29 | 3.8 s | 0 of 29 | 2 of 56 |
| Sonnet 5.6 | with the note | 29 | 3.0 s | 0 of 29 | 0 of 60 |
| Haiku 5.5 | bare | 30 | 9.0 s | 12 of 30 | 10 of 58 |
| Haiku 5.5 | with the note | 27 | 3.0 s | 0 of 27 | 0 of 55 |

"Middle" means: if all runs stand in a row from the quickest to the slowest, it is the one in the middle.

- **Never spoke** means that the agent wrote its answer on the screen but did not say it with `say.sh`. Whoever only listens hears nothing. 9 of these 12 cases came with Steering.
- **Haiku 5.5 often finishes its task first and answers then,** although it was stopped: with bare words in 15 of the 28 stopped runs that spoke, with the note in 5 of 27. That is why its middle wait with bare words is 9 seconds.
- **The note is no guarantee.** In the first tests it was always there, and Haiku 5.5 still stopped working in 18 of 75 runs after "Wait, how far are you?".
- **Is one way in safer?** We cannot say. Haiku 5.5 gave up in 6 of 20 runs with Steering: send now, in 6 of 18 with Escape, then send, and in 0 of 19 with Plugin: hard. But Claude Code adds its own sentence to the plugin's words, which asks for an answer, and Escape leaves a line that says the request was interrupted. So it may be the wording, not the way.
- **How sure is it?** The plan spread the note evenly over all runs, so the comparison is fair. But we saw Haiku 5.5's giving up on the way; it was not a planned test. In the 40 runs of the formula test it happened twice more, both with bare words.

**Why a note may be needed.** In single tries with Opus 5.6 we read the saved conversation. A model that is stopped while it only thinks is often not told so: with Steering: send now and Plugin: hard the conversation holds no line about an interruption, with Escape it usually does ([question 6](#what-the-model-sees-after-an-interruption)).

## 5. How long until I get what I want?

| Your question | The short answer |
|---|---|
| [I ask something and wait for the answer](#wish-1-only-a-reply) | Stop it: 3 seconds instead of 8. |
| [I go away until the work is finished](#wish-2-only-the-old-work) | Let it finish: 7 seconds instead of 15. |
| [I wait for the answer and the work](#wish-3-both) | Let it finish: 8 seconds instead of 15. |
| [Does it matter when I cut in?](#early-or-late) | Only if you let it finish: the later, the shorter you wait. |
| [Does the way I cut in change the result?](#does-the-way-i-cut-in-change-the-result) | Mostly by one thing: whether it stops the agent or lets it finish. |
| [What if it is not thinking?](#what-if-it-is-not-thinking) | With nothing to do, every way is quick. While it writes or runs a command: stop it, or you may wait for the end. |

The seconds are an example: Opus 5.6 at medium, cut in halfway. Where you wait for an answer, they run until its first word. Your own speaking, the time to understand it and the voice of the agent come on top. More thinking takes longer.

**It depends on what you want.** The agent does the same each time. But your wait ends when you have what you wanted: the reply (wish 1), the old work (wish 2), or both (wish 3).

![The same interruption for three wishes. Above what the agent does, below how long you wait. Only a reply: 3 seconds if you stop it, 8 if you let it finish. Only the old work: 15 or 7. Both: 15 or 8](gallery/goals.svg)

*To see:* Compare the orange bars: that is your wait. The green ✓ marks the way with the shorter one. The dots right below are real runs, blue for the reply and brown for the old work. Below, each wish has its own part: how much thinking can you afford?

"Everything done" means both: the reply and the old work. **Changing the old work, such as "take 4 instead of 5", we did not test.** The seconds for the old work come from a part of the formula that was not tested on new runs.

### Wish 1: only a reply

**What you do:** you ask something and wait for the answer. You go on as soon as you have it. When the old work is finished does not matter to you now.

**Stop it.** With Opus 5.6 and Sonnet 5.6 the first word of a reply then comes after about 3 to 7 seconds, as middle values from low to max. Stopping Haiku 5.5 does not reliably bring a quick reply: with our note 21 of 27 stopped runs replied within 10 seconds, with bare words 14 of 30.

![You can wait 4 seconds for a reply: go straight down, the colour you meet is the highest thinking level that fits](gallery/reply-fits.svg)

*To see:* With 4 seconds, a stopped Opus 5.6 may think at xhigh and a stopped Sonnet 5.6 at medium. If you let it finish, nothing fits: the first reply takes about 9 seconds. **Opus 5.6 at max needs more than the picture promises:** in the big experiment 10 of 12 stopped runs replied within 5 seconds, but in the first tests, after "how far are you?", only 4 of 15. Within 10 seconds all of them did.

A level "fits" when four of five runs are in time. That is why these seconds are a little higher than the middle values in the picture above.

**And with every run, split by when you cut in:**

**How to read the big one.** The same colours, now for each moment you cut in: at 1/8, 1/4, half and 3/4 of the task. Each dot is a real run. Close together means that you can rely on the time; far apart means that it can surprise you. [Open the picture alone](gallery/reply-all.svg) and point at a dot: it shows the name of the run.

![Every run as a dot: seconds until the first word of a reply, for each model and level, stopped or not](gallery/reply-all.svg)

*To see:* "Stop it": the coloured bars stand still; with Opus 5.6 and Sonnet 5.6 a reply comes within seconds, whenever you cut in. "Let it finish": the later you cut in, the further the colours move to the left, and the more thinking fits.

**A second experiment agrees roughly.** In the 450 first tests, a stopped Opus 5.6 needed about 2 seconds from the arrival of your words to its first word, from low to xhigh, much as in the big experiment. At max the two differ: 5 seconds after "how far are you?", against 3 in the big experiment. [Every run of those tests](#does-a-second-experiment-say-the-same) stands in question 7.

**And if the old work may go?** Then this wish is the right one too. In the first tests nearly every run dropped the work after "leave that": 75 of 75 with Opus 5.6, 74 of 75 with Sonnet 5.6, 75 of 75 with Haiku 5.5. Those runs were all stopped; letting it finish was not tested with these words.

The same question at the lowest and at the highest thinking level, as recordings from the first tests:

![Moving recording: Opus 5.6 at low is asked how far it is](gallery/story/thinks-low.svg)

*To see:* Opus 5.6 at low. Watch how soon the clock turns green.

![Moving recording: Opus 5.6 at max is asked how far it is](gallery/story/thinks-max.svg)

*To see:* Opus 5.6 at max, the same question. It thinks longer before its first word.

### Wish 2: only the old work

**What you do:** you tell it something and need no answer. You turn to something else, and you come back for the finished work.

**Let it finish.** Your words then wait until its thought is done, and the work is complete little or no later than without you (for Sonnet 5.6 at xhigh and max we [cannot be sure](#the-old-work)). Or say nothing: that is as quick.

![Your seconds along the top, two bars for each model: the highest thinking level at which the old work is complete in time](gallery/work-fits.svg)

*To see:* In 10 seconds you get the old work only if you let it finish: Opus 5.6 up to high, Sonnet 5.6 at low.

**And with every run, split by when you cut in:**

![Every run as a dot: seconds until the old work is complete, for each model and level, stopped or not](gallery/work-all.svg)

*To see:* "Stop it": the colours stand still behind the ten seconds, whenever you cut in. A stopped agent mostly starts over, so it does not matter how far it was. "Let it finish": the later you cut in, the further they move to the left.

[Open the picture alone](gallery/work-all.svg). We looked at this wish only after we had the data.

### Wish 3: both

**What you do:** you ask something, and you can go on only when you have the answer and the finished work. If you stop it, you read the answer early and then wait for the work. If you let it finish, the work comes first and the answer right after it.

**Let it finish, unless you cut in very early.** The reply comes later, but both together, the reply and the old work, are there sooner. At 1/8 the two choices are close, with two exceptions: Opus 5.6 at max, where letting it finish is quicker, and Haiku 5.5 at low, where stopping is quicker, also at 1/4. But 4 of its 12 stopped runs brought no right result, and these seconds leave them out.

![Your seconds along the top, two bars for each model: the highest thinking level at which everything is done in time](gallery/both-fits.svg)

*To see:* If you stop it, this picture is the same as for wish 2, because the old work comes last; if you let it finish, the reply comes last.

**And with every run, split by when you cut in:**

![Every run as a dot: seconds until everything is done, for each model and level, stopped or not](gallery/both-all.svg)

*To see:* The same as for the old work: only with "let it finish" do the colours move into the ten seconds, and only if you cut in late.

[Open the picture alone](gallery/both-all.svg). We looked at this wish only after we had the data.

### Early or late?

**Cut in early, and stopping costs little or nothing extra until everything is done. The later you cut in, the more letting it finish wins.** At 1/8, stopping costs 0 to 3 seconds more with Opus 5.6 and Sonnet 5.6. The exception is Opus 5.6 at max: about 8 seconds (3 to 12).

![One task, cut in at 1/8, 1/4, half and 3/4. If you stop it, you wait about 15 seconds each time. If you let it finish, you wait 14, 12, 8 and 5 seconds](gallery/early-late.svg)

*To see:* Look at the orange bars: above they stay equally long, below they get shorter. The dots are the real runs: once converted to the length of this task, 94 of 117 end within 3 seconds of their bar.

**How sure is that?** The bars come from a formula that was made from these same runs, so the dots show how much single runs differ; they are not a new test. Your own wait will differ in the same way. The cut itself needs no dots: a program made it, and all 346 came within 0.2 seconds of the planned second. "Half" means half of the time that this task usually takes.

This is one example. The big pictures under the three wishes show it for every model and level. So if it has only just started, stopping costs you almost nothing extra; if it is nearly done, let it finish. It is clear for Opus 5.6 and weaker for Sonnet 5.6; Haiku 5.5 is only rough. With Haiku 5.5, stopping has another price: 12 of its 57 stopped runs gave the old work up. At 3/4, 14 runs are missing (Haiku 5.5: 7, Sonnet 5.6: 4, Opus 5.6: 3): their work was finished before we could cut in. So "3/4" means: still busy at 3/4 of the usual time. We looked at this after we had the data; it was not planned.

### Does the way I cut in change the result?

**Yes, but mostly by one choice: whether it stops the agent or lets it finish.** There are six ways ([question 2](#2-how-can-i-cut-in)): three stop it, three let it finish.

![Six ways to cut in, one line each. The three that stop the agent bring a reply after 3 to 4 seconds, and all is done after 15. The three that let it finish bring the reply after 7 to 9 seconds, and then all is done](gallery/ways-picture.svg)

*To see:* The blue dots sit close together after every way that stops. After the three ways that let it finish they spread much wider, because you wait for the end of its thought. Whether it is 7, 8 or 9 seconds among those three may be chance.

**How much time does each way itself cost?** The way costs a fixed bit of time. The big difference is what it waits for: nothing, or the end of the thought. We looked at three times: until the words reach the model, until the first word of the reply, and until the old work is complete. If a way stops the agent, the clock starts at your cut. If it waits for the thought, the clock starts when that thought is finished.

![All six ways at three stations. Until the words arrive, each way has its own fixed time: 0.2, 0.9 and 1.3 seconds if it stops the agent, 0.15 after the end of the thought if it waits. At the first word of the reply the ways overlap. When the old work is complete, only stopping or waiting counts](gallery/fades.svg)

*To see:* At the top each way has its own narrow cloud. Further down the clouds of three run into each other.

- **Until your words arrive, each way costs a fixed, predictable time.** If it stops the agent: about 0.2 seconds with Plugin: hard, 0.9 with Steering: send now, 1.3 with Escape, then send. A part of that is our own program waiting: 0.8 seconds after Escape, and 0.25 before Ctrl+X. If it waits: about 0.15 seconds after the end of the thought, with all three ways. For all six we also compared tasks, models, thinking levels and questions: the time stays the same, as the last part of the picture shows. It does not depend on your wish either: in the 450 first tests, which used the three ways that stop, it was the same for "how far are you?" and for "leave that". If you build a way of your own, this is the part that you can change.
- **Until the reply,** the model adds its own time. Among the three ways that stop Opus 5.6, the way still explains about a third of the differences (between runs at the same thinking level); with Sonnet 5.6 and Haiku 5.5 we cannot see it any more.
- **Until the old work is complete,** it only counts whether the way stops the agent or waits. Among the three of a kind we see hardly any difference. How long the task is decides the rest.

### What if it is not thinking?

**With nothing to do, it answers at once, whichever way you use. While it writes or runs a command, stop it, or you may wait until that is over.** Everything above was about an agent that is thinking.

![Seconds until the answer for all six ways. With nothing to do: 1 to 2. While it writes: 1 to 2 if you stop it, about 10 if you let it finish. While it runs a command of 20 seconds: 1 to 4 if you stop it, 4 with plain Steering, 19 to 20 with the other two](gallery/not-thinking.svg)

*To see:* The orange bars are your wait. They get long only where a way lets the agent finish something first. Plain Steering is the exception with a command: it moves the command into the background, so the answer comes before the command is over.

This we tested only with Opus 5.6 at medium, with five runs for each way and moment. The question was "What is 7 times 8?", and the clock stopped at the written answer. [The old picture](gallery/ways-in.svg) has the same runs, and those cut in while it was thinking. Do not read its 14.5 and 14.9 seconds as the usual wait: there Opus 5.6 did the whole old sum before it answered. In the big experiment it answered first in all 29 stopped runs with bare words. In the 14.9 seconds something else happened too: Escape had put the old task back into the input line, so the model got the task and the question together.

**Your own seconds,** for each model, thinking level and way, stand [at the back](#look-up-your-own-seconds).

## 6. Is its work lost?

**Mostly yes, with all three models, by the borders that we fixed before the runs.** Whenever we cut in, the agent then needed about as long as for a whole task. **For Opus 5.6 this verdict hangs on how one single run is counted** ([question 7](#7-can-i-trust-it)). For Haiku 5.5 it covers only the runs that went on.

### What does the agent say itself?

**Ask a stopped Opus 5.6 about its work, and it nearly always says that it has only just started, however long it has been thinking.** So do not take that answer as its real progress.

![Fourteen stopped Opus 5.6 runs, at least halfway through, after 5 to 43 seconds of thinking. Twelve said that they had just started](gallery/just-started.svg)

*To see:* The longest one had been thinking for 43 seconds. It said: "I have only just started, so there is no answer yet."

The first tests say the same: after "how far are you?", all 150 stopped runs of Opus 5.6 and Sonnet 5.6 said that nothing or hardly anything was done yet. (We sorted the answers with a word search and read a part of them.) In the big experiment Sonnet 5.6 and Haiku 5.5 mostly just named their task. This fits lost work, but it does not prove it: it shows what the agent says, not what it still knows. We noticed it after we had the data.

### What the model sees after an interruption

**If you stop it while it thinks, its unfinished thought is not in the conversation.** That was so in all 173 stopped runs of the big experiment. Whether it is told of the interruption depends on the way: Escape left the line "[Request interrupted by user]" in all 56 runs, the other two ways left no such line in 117. Our note says it in words.

The table shows single tries with Opus 5.6, read in the saved conversation. There the task was the very first message, and Escape then left no line: it joined the old task and the new words.

| Interrupted | What the conversation holds afterwards | What the model made of it |
|---|---|---|
| while thinking, with Steering: send now | the task, then the new message | noticed nothing; did both |
| while thinking, with Plugin: hard | the task, then a message marked as the plugin's | guessed it, because the task had no answer yet |
| while thinking, with Escape, then send | one message: the old task and the new words, joined | noticed nothing |
| while writing, with Escape, then send | the text so far, then "[Request interrupted by user]" | knew it, and knew how far it had got |

### The puzzle

In the first tests, Opus 5.6 and Sonnet 5.6 had worked for about four seconds when somebody asked "how far are you?". After their answer they needed about as long as for the whole sum.

![Moving recording: the sum without an interruption](gallery/story/sum-alone.svg)

*To see:* Nobody cuts in. Here the red clock measures the work: how long the whole sum takes.

![Moving recording: the same sum after an interruption](gallery/story/sum-interrupted.svg)

*To see:* Somebody cuts in after four seconds. The red clock measures the time from the answer to the number: about as long as the whole sum.

![Every run after the question: how much longer than the whole sum in one go](gallery/is-the-thought-lost.svg)

*To see:* If the four seconds had been kept, the dots would lie around the red line; 116 of the 120 runs lie nearer to the black one.

But there are two explanations. Either the thought was lost and the agent began again. Or it kept the thought and needed about four seconds to find its way back in. We always cut in at the same moment, so these runs cannot tell the two apart.

### How to tell the two apart

Cut in at different moments. The two explanations then look different:

![If the thread is lost, every bar is 40 seconds. If it is kept, the bars fall from 35 to 10 seconds](gallery/plan-kept-or-lost.svg)

*To see:* This is a drawing with invented numbers: lost work gives bars of the same height, kept work gives bars that fall.

### What came out

The big experiment cut in after 1/8, 1/4, 1/2 and 3/4 of the task.

![Every stopped run as a dot, for each model, with a line through them](gallery/kept-or-lost.svg)

*To see:* Kept work would make the line fall; no line falls clearly, and for Opus 5.6 the verdict "mostly lost" hangs on one run.

The *slope* says how steep the line is. 0 is flat: cutting in later saves nothing. -1 means that every second of work before the cut is a second less afterwards. We had fixed the borders before the runs. If the whole range lies above -0.4, we say "mostly lost". If it lies below -0.6, we say "mostly kept". Everything else is "we can't tell".

| Model | Runs in the line | Slope | 95 % range | By our borders |
|---|---|---|---|---|
| Opus 5.6 | 58 | -0.04 | -0.19 to 0.11 | mostly lost, but this hangs on one run |
| Sonnet 5.6 | 58 | 0.31 | 0.00 to 0.63 | mostly lost |
| Haiku 5.5 | 44 | 0.04 | -0.23 to 0.30 | mostly lost, for the runs that went on |

The same without a formula. The numbers are the middle time from the cut to the result, and 1 is a whole task:

| Cut in at | 1/8 | 1/4 | 1/2 | 3/4 |
|---|---|---|---|---|
| Opus 5.6, stopped | 1.21 | 1.03 | 1.09 | 1.15 |
| Sonnet 5.6, stopped | 1.26 | 1.26 | 1.27 | 1.56 |
| Haiku 5.5, stopped | 1.03 | 0.96 | 0.91 | 1.04 |
| Opus 5.6, let finish | 0.83 | 0.72 | 0.43 | 0.21 |

- **The last row is a check.** Where nothing is stopped, less must be left the later we come. That is what we see, so the clock and the moments are right.
- **Sonnet 5.6's slope of 0.31 (0.00 to 0.63) may mean that it took a little longer the later we cut in.** Our usual time for Sonnet 5.6, which was too short ([question 7](#7-can-i-trust-it)), may explain a part of it; we can't say more. The same usual time makes its values above 1 partly too high.
- **The amount of text says the same.** Seconds depend on how busy the service is. Tokens, the pieces of words that a model writes, do not. After the cut, the middle run wrote 0.99 of a whole task with Opus 5.6, 1.02 with Sonnet 5.6 and 0.96 with Haiku 5.5.
- **This answers the puzzle.** An agent that kept its thought and only needed some seconds to find its way back would still give a falling line.

## 7. Can I trust it?

**The direction yes, the exact seconds only in part.** These are the weak points, the most important first.

### One forgotten rule decides the verdict for Opus 5.6

In one Opus 5.6 run, the result came 0.53 seconds after the cut. Our words arrived only after 0.65 seconds. So nothing was stopped. A rule in our plan, written before any run, says that such a run counts as "finished before". Our program did not contain this rule, and we noticed that only after we had seen the result.

- **With the rule,** as planned: slope -0.04, range -0.19 to 0.11, "mostly lost".
- **Without the rule:** slope -0.19, range -0.43 to 0.06, "we can't tell".

### Does a second experiment say the same?

**Partly. The first tests were a separate experiment: 450 real runs, one task, always cut in after about four seconds, only the three ways that stop the agent.** From low to xhigh, Opus 5.6 replies about as quickly in both. Two things differ. From high on, Haiku 5.5 is much quicker in the first tests than in the big experiment. We do not know why. One difference is the note: in the first tests every run had it, in the big experiment only half. Another one: in the first tests Haiku 5.5 could think ahead before the clock started, and did so in 39 of 175 runs. That can explain a part at most. Do not plan with Haiku 5.5's seconds. And Opus 5.6 at max is slower after "how far are you?". This picture counts until the model is asked, about a tenth of a second after your words arrive; that is why its numbers are a little larger: about 0.4 seconds with Plugin: hard, 1.0 with Steering: send now, and 1.5 with Escape, then send. That part of the wait is the same at every thinking level. A part of it is our own program waiting: 0.8 seconds after Escape, and 0.25 before Ctrl+X. [Open the picture alone](gallery/time-budget.svg).

![How much thinking can I afford: for each model and each way to stop the agent a coloured bar, with every run of the first tests on top](gallery/time-budget.svg)

*To see:* Compare it with [the picture under wish 1](#wish-1-only-a-reply). From low to xhigh, every stopped Opus 5.6 run replied within 5 seconds, in both experiments. At max, many runs here took longer. The grey part on the left is the time that your words need to arrive. The quicker the way in, the more thinking fits into the same seconds. [The list of its dots](gallery/time-budget-runs.md) leads to the recording of each run.

### The formula: good for Opus 5.6, not for Haiku 5.5

We chose 20 combinations that had never run and saved a forecast of the wait for each. Then each ran twice.

![Twenty forecasts, saved first, and the real runs: most dots lie close to the forecast, the Haiku 5.5 ones often far away](gallery/forecast.svg)

*To see:* The blue line is the forecast and the pale bar its range; the red dots are real runs that fell outside.

| Model | Combinations | Typical miss of the forecast | Two real runs differ by |
|---|---|---|---|
| Opus 5.6 | 9 | 8 % | 9 % |
| Sonnet 5.6 | 6 | 13 % | 15 % |
| Haiku 5.5 | 5 | 70 % | 29 % |

- **Opus 5.6:** all 18 waits lie inside our range. The typical miss is 8 % when we stopped it and 14 % when we let it finish.
- **Sonnet 5.6, stopped:** the typical miss is 11 %, and all 8 waits lie inside. **Let it finish:** we have only three waits, too few to say.
- **Haiku 5.5: its seconds are rough.** In one combination the forecast was 25 seconds, and the runs took 3 and 4. Do not plan with them.
- **The planned test took all 20 combinations together.** The formula passed, but only just: 16 % off, where about 18 % was allowed. With another 20 combinations it could have failed. We split the result by model only after we had seen it.
- **Only the wait was tested,** not how much later the work is finished.

### The usual time for Sonnet 5.6 was too short

The delay of the old work ("later by" in the table [at the back](#look-up-your-own-seconds)) compares with the usual time of a task. For Sonnet 5.6 that time rests on only two undisturbed runs per task at each level, and at xhigh and max those were quick ones. In the middle, later runs that nobody stopped took 1.47 times as long at xhigh and 1.22 times at max. So Sonnet 5.6's delays at these two levels are probably too high. The estimates for how much go from 3 to 10 seconds. The verdict "mostly lost" stays the same if the later runs are added: slope 0.21, range -0.07 to 0.49.

Haiku 5.5's usual time is shaky too. Its verdict also stays the same when we calculate again with all runs that nobody stopped.

### The latest moment carries much of the verdict

Without the runs cut in at 3/4, the slopes are -0.25 (-0.50 to -0.01) for Opus 5.6, 0.06 (-0.49 to 0.60) for Sonnet 5.6 and 0.04 (-0.49 to 0.58) for Haiku 5.5. None of them points to "kept", but the ranges are too wide for a verdict.

Two sentences in our plan contradicted each other here. By the older one, the answer would then be "we can't tell" for all three models. By the newer one, the verdict stands unless the line without these runs points the other way. Both were written before the big round. We noticed the contradiction afterwards, and we follow the newer one.

### What we do not know

- **A correction, such as "take 4 instead of 5".** It may well be a common reason to cut in, and we never tested it. We only asked, or said that the work is not needed any more. So we cannot say whether to stop the agent for a correction.
- **Your own speaking.** Our clock starts when the words are ready. In a call, the time to say your sentence, to hear it and to speak the reply comes on top.
- **Other work.** All tasks were pure thinking: a sum, a walk, a route. Writing, research and code were not tested as tasks; we only cut in while Opus 5.6 wrote or ran a command.
- **Long sessions.** Each session was very young: one task, one spoken sentence.
- **Real conversations.** Each agent was alone in a terminal, without a real voice and without other agents.
- **A second interruption.** Every run was cut in on at most once.
- **Which part of the note helps.** We compared the whole note with bare words.
- **Other places and times.** This was one evening and night, one machine, one account and one version of Claude Code.
- **How long the plugin way will last.** We did not find its call for ending a turn on the public pages that we read, so it may change.
- **Why it takes the time it takes.** Where we say why, it is our explanation from the times. We cannot see the thoughts.
- **Another Claude model, Fable 5.2,** was not run.

### What was checked

Nobody from outside has checked this work. Claude agents planned it, wrote the programs, ran them, counted and wrote the report. A person set the questions and the limits and decided to publish. So Claude was tested by Claude, and Anthropic neither made nor approved this.

These checks were made by the same group of agents. Two more programs, written separately, counted the big experiment again from the session logs and found no difference. In the first tests, a second reader, also one of these agents, judged 40 recordings without knowing what our program had said. In 38 the two agreed; the other two are Sonnet 5.6's two runs in [question 4](#4-does-it-get-it-right).

## 8. How do I repeat it?

All programs, results and recordings are in the repository of this report. File names on this page are paths in it.

There are three ways: repeat our calculation, analyse the logs in your own way, or make new runs.

| Goal | New runs | What you need |
|---|---|---|
| 1. Repeat our calculation | none | Python 3.11 or newer, and numpy for some of the programs. No Claude account |
| 2. Analyse the logs yourself | none | Any tool that reads lines of JSON, a common text format. No Claude account |
| 3. See one interruption | 1, about half a minute | Podman or Docker, and a Claude account that includes Claude Code |
| 3. Make the first tests again | 450, 120 and 75 | the same |
| 3. Make the big experiment again | 90 undisturbed, then 375, then 40 | the same, and numpy for the calculations |

### 1. Repeat our calculation

**Every picture has one last step:** the programs draw the short model names, and `python3 full_names.py PICTURE.svg` (in `kit/`) adds the versions.

There is one row for each run in [results/](results/). All commands start in the folder `kit`. After each one stands the line that should come out, among others. We ran them on a copy to get these lines.

**From the logs to the rows.** This program reads each session log and recording again and compares it with its row: the model, the moment of the cut, the first word, the result.

```
python3 verify.py ../results/confirm.jsonl ../recordings/big-confirm
  40 of 40 sane
```

**The first tests** (question 4):

```
python3 analysis.py ../results/main.jsonl
  454 runs made, 4 did not count (message did not arrive: 3, finished before: 1), 5 complete blocks, 450 runs analysed, 0 combinations missing in them.
```

**Is the work lost?** (question 6, needs numpy):

```
python3 compare_main.py ../results/main-round.jsonl ../gallery/kept-or-lost.svg ../results/undisturbed.jsonl
  opus 58 slope -0.04 (-0.19 to 0.11) MOSTLY LOST | without the last moment -0.25 (-0.50 to -0.01)
```

**How the runs ended** (question 4):

```
python3 endings.py ../results/main-round.jsonl
  haiku stop it           61 runs: 44 finished, right, 1 finished, wrong, 12 gave the task up, 4 finished before we cut in, 2 never spoke an answer
```

**Was the usual time right?** (question 7, needs numpy):

```
python3 second_usual.py ../results/main-round.jsonl ../results/undisturbed.jsonl
  sonnet xhigh   13 runs  1.47   | 12 runs   13.0 s   10.0 s
```

**Did the forecasts hold?** (question 7, needs numpy):

```
python3 bars.py test ../results/forecasts.json ../results/confirm.jsonl
  typical miss 16 %, two real runs differ by 12 %; inside the range 35 of 39 -> THE FORMULA HOLDS
```

**The note** (question 4). This one also draws its picture again, as `compare_main.py` does:

```
python3 note.py ../results/main-round.jsonl ../results/read-by-hand.json ../gallery/note.svg
  haiku bare hard runs 30 middle 9.0, half of them 3.4 to 38.0 gave up 12 | all 58 never spoke 10
```

### 2. Analyse the logs in your own way

You do not have to follow our calculation. The logs are there so that somebody can ask other questions, set other borders or count differently.

**Before you download:** the recordings are about 435 MB.

Each run that counts has two files in [recordings/](recordings/): the session log (`.session.jsonl`), which Claude Code writes itself, and the recording of the screen (`.cast`). In a session log each line is one record with a `type`.

| You look for | Where it stands in the session log |
|---|---|
| Who said what, and when | records `user` and `assistant`, each with a `timestamp` |
| When our words arrived | a `user` record with the words; if they came in the middle of a turn, an `attachment` of the type `queued_command` |
| Commands and their answers | in `assistant`, blocks of the type `tool_use`; the answer is a `tool_result` in a `user` record |
| The first spoken word | the first `tool_use` with `sh say.sh` after our words |
| Tokens | in `assistant`, under `message.usage`, for example `output_tokens` |
| Model and thinking level | in `assistant`, `message.model` and `effort` |
| When the model was asked | records `api-request`, with a `timestamp` |
| What Claude Code itself adds | records `attachment` and `api-request-blob` |
| How long a turn took | records `system` with `turn_duration` |
| The thinking | blocks of the type `thinking`, but only encrypted: the readable text is empty |

Some small record types have no time. The log does not show when the thinking on the screen stopped; only the recording does.

**The recording** holds everything that the terminal printed, each piece with its second. To watch one: `asciinema play recordings/big-confirm/NAME.cast`.

**How to find a run.**

- **Big experiment** ([main-round.jsonl](results/main-round.jsonl)): `file` is the name of the run, and `part` names the folder: `main3` is `recordings/big-main3`. A second attempt has `-attempt2` at the end of its name. A run counts if `used` is true.
- **Test of the formula** ([confirm.jsonl](results/confirm.jsonl)): `file`, in `recordings/big-confirm`.
- **The others:** the name is made of the values in the row, for example `recordings/main/haiku-low-key-leave-1`, `recordings/ways/enter-idle-1` or `recordings/undisturbed/alone-opus-low-multiply-1`.

In a row of the big experiment, `interrupted_at` is the moment of the cut, `first` the seconds to the first spoken word, `number_after` the seconds to the result, and `right` says whether the result was right.

**What was changed in the logs.** The logs are complete. We changed only two things: ids are replaced by numbers, and in one recording the name of the computer. They also contain Claude Code's built-in instructions and the encrypted thinking, which we can't read. Nobody but Anthropic can, so it is the one part that we could not check for private data. The number of lines and the checksum of every log, raw and published, stand in [recordings/checksums.tsv](recordings/checksums.tsv). What stood in the replaced places, a reader cannot check.

### 3. Make new runs

**One run.** The container brings everything in the versions that we used. [run.sh](run.sh) builds it and starts one run:

```
export CLAUDE_CODE_OAUTH_TOKEN=…     # your own; `claude setup-token` gives you one
sh run.sh
```

Results and recordings land in `out/`. The login is handed over only while the container runs and is not stored in the image.

**The whole study.** Without the container you need Linux or macOS, Python 3.11 or newer, tmux (a program that runs terminal sessions in the background), and Claude Code with an account.

```
cd kit
python3 matrix.py --only "opus,medium,key,how far"  # first tests: one run
python3 matrix.py --blocks 5                        # first tests: 450 runs
python3 ways.py --blocks 5                          # first tests: 120 runs
python3 baseline.py --blocks 5                      # first tests: 75 runs
python3 series.py --part twice                      # big experiment: 90 runs that nobody interrupts
python3 series.py --jobs jobs-main.json --out main.jsonl         # big experiment: 375 runs
python3 series.py --jobs jobs-confirm.json --out confirm.jsonl   # the test of the formula: 40 runs
```

Add `--casts FOLDER` and every run is recorded. The 450 runs, five at a time, took from 20:52 to 21:28. A few logs hold a cost record (type `cost-state`); we did not evaluate it.

**What one run does,** in case you want to build it yourself:

1. It starts Claude Code in an empty folder, so that no project instructions are read: `claude --setting-sources project --strict-mcp-config --plugin-dir ./plugin --model … --effort …`.
2. The agent first says "I am starting". In the big experiment the task arrives only in the answer to that command, so nobody can think ahead. The first tests put the task into the first message.
3. It waits: about four seconds in the first tests, a share of the usual time in the big experiment.
4. It cuts in. With Escape it waits 0.8 seconds before it types. The plugin looks into a file every 0.2 seconds, ends the turn with `$.turn.abort` and hands the message over with `$.prompt.submit`. The whole plugin is about 30 lines: [kit/plugin/hooks/register.ts](kit/plugin/hooks/register.ts).
5. It reads the times from the session log. The clock stops at the first `say.sh` command.

**Why the agent must speak first.** If you press Escape before the model has done anything, Claude Code takes the task out of the conversation and puts it back into the input line. Then the three ways that stop the agent do not hand over the same words.

**Not tried:** that somebody who did not build this makes new runs with only this text in hand. We made all runs ourselves.

### Licence

The programs are under the MIT licence. The text, pictures, results and recordings are under CC BY 4.0: use them for anything, and name the source. The logs also hold Claude Code's own built-in text: instructions, descriptions of its tools, reminders. That text is Anthropic's, not ours, and our licence does not cover it.

### Share your own results

A session log can hold your email address, your name or folder names. Before you share logs, run

```
python3 clean.py ../out/recordings ../recordings
```

It copies the files and replaces private values by a visible mark such as `[removed: email]`. Then look through the files once more yourself: the script finds only what it knows.

## 9. Where can I use this?

Find your situation, ask the questions, then decide.

### Where does this matter outside a terminal?

**It depends on two things: how alert the agent has to be, and how fast it has to reply.** *Alert* means: must it hear every word at once, only certain words, or may it hear you later? A robot has no second to lose. A driver has a few. A report overnight has until the morning. Our seconds say something only when you know which of these is yours.

![Ten situations on a map: across, how soon the agent has to answer; down, how alert it has to be. The hardest corner is every word at once and an answer in seconds: a call, the phone, the car, the kitchen](gallery/alert.svg)

*To see:* The robot and the watch at night both have to hear one certain word at once. But the robot must act in a split second, and the watch may take its time to find the cause.

**Hearing and replying need different answers.** If the agent must hear you at once, something has to listen while it thinks: a second agent, or a program that knows which words may stop it. If it must reply fast, it has to think less, or somebody else replies. In our runs a stop reached a thinking agent after typically 0.2 to 1.3 seconds, but its first word took about 3 seconds (Opus 5.6 at medium). Without a stop, it hears you only when its thought is over. So ask two questions about your own situation: what must it hear, and by when? And how long may the reply take? The first decides what may stop it. The second decides which model, and how much it may think.

![Ten situations sorted by the time they give: a robot's brake and a game need less than a second, a call, the phone, the car and the kitchen 2 to 10 seconds, a watch at night, programming and a team of agents seconds to minutes, a report overnight until morning. Blue band: the first word of a stopped model, 1.5 to 10 seconds](gallery/haste.svg)

*To see:* Find your own situation. Left of the blue band no model is quick enough. Inside it, our numbers decide: stop it, and choose how much it may think. Right of it, let it finish.

**Three scenes show how far apart situations can be:** a split second, a few seconds, a whole night. The call is real, we work that way; the other two are ideas. We tested none of them. How much time each one gives is our judgement, except where a source is linked. Where we count replies, they are the stopped runs of Opus 5.6 and Sonnet 5.6 in our big experiment; speech recognition and voice come on top.

![A robot takes a box from a shelf, and a person calls out to it](gallery/scene-robot.svg)

*To see:* No model is in time here: the blue line, the first word of a stopped model, begins far to the right of the diamond.

**A robot's brake.** It plans its next move, and somebody calls: "Wait, not that one!" In our runs even a stopped Opus 5.6 at medium needed about 3 seconds to its first word. At walking speed that is about 4 metres. So a model must never be the brake, here and wherever a late answer can hurt somebody. The brake is a switch without a model, and the model only gets the new order. *Find out first:* measure the time from the call to the first right movement, and whether the new order gets through.

![A person with a headset and three agents on one voice line; two of the agents are thinking](gallery/scene-call.svg)

*To see:* Two seconds. Only 7 of our 116 stopped replies of Opus 5.6 and Sonnet 5.6 were that quick. So somebody else has to listen and answer.

**In a call with several agents.** A person talks with three agents on one voice line, and says "wait" while one of them is thinking. This one is real: this report was discussed that way. An agent that thinks does not hear, unless something stops it. In talk between people most answers to a yes-or-no question [begin within a fifth of a second](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC2705608/). *Find out first:* measure from the end of the person's sentence to the first sound of a reply, with speech recognition and voice included, with one, two and three agents. Count how often the person has to say it again. *Then decide:* who may be stopped, who does the long thinking, and who stays free to answer. We build such calls ourselves, and we use the results of this report for them.

![One person and three agents on one voice line. Today: the person says "wait" while two agents think and do not hear it, says it again, and then both answer at once. One idea to test: the agent that talks does no long work, so somebody always hears](gallery/our-call.svg)

*To see:* Above, the first "wait" reaches nobody who would answer. Below, the one who talks is free, so once is enough. Whether that works, we have not tested.

![A person asleep at night, and an agent that writes a long report](gallery/scene-report.svg)

*To see:* A whole night. Here the model may think as long as it likes.

**A report overnight.** An agent writes a long report until the morning, and late in the evening you add a wish. Nobody waits, so stopping would only cost work. The one thing that counts is that the wish is in the report in the morning. *Find out first:* add a wish early, halfway and late, and count the reports that have it. *Then decide:* how late a wish may come, and where it is read: at the end of each chapter, for example.

### Questions to start from

We measured the seconds. What people need, when an agent should stop, and whether a second agent really helps, is still open. So here are questions to ask yourself, whatever you build. The scenes are examples of them, not a list to work off.

![Four people, each with a question. Designer: how does somebody know that they were heard? Engineer: which words may stop it, and what is saved? Product person: what costs more, a late answer or a lost thought? Researcher: does it hold for other models and real work?](gallery/roles.svg)

*To see:* Four people look at the same interruption. Each one sees another question.

**If you design it:**

- **How does the person know that they were heard?** *To find out:* try it with and without a small sign, a "hm" or a light, and count how often they say it again. *For example:* in a call, silence sounds like a broken line.
- **What do they want back: an answer, the old work, both, or neither?** *To find out:* ask right after the interruption, not a week later. *For example:* the player who shouts "Forget it, run!" wants neither.
- **Does the person know what cutting in costs?** *To find out:* ask right away: "What do you think happened to the work?" Compare it with what did happen.

**If you build it:**

- **While my agent thinks, who is listening?** *To find out:* say one word to it at ten random moments. Write down when anything in the program noticed it, and separately when it answered. Two numbers, never one. *For example:* the watch at night must hear at once, and may answer later.
- **Which words may stop it, and who decides that:** the model, a small program, or the person? *To find out:* collect 50 real sentences that people said during the work. Let people sort them into "now" and "can wait", and count where the agent sorts differently.
- **What is saved when it stops?** *To find out:* stop it on purpose, and look at what is left in the files and in the conversation. An unfinished thought is not there ([question 6](#6-is-its-work-lost)).
- **Does my agent know how far it is?** *To find out:* ask it halfway, and compare the answer with the clock. A stopped Opus 5.6 nearly always said that it had only just started. The program around it knows better, and could tell it.
- **Until when can it still hear a correction?** *To find out:* walk through the task and mark the step that cannot be taken back. *For example:* the moment when the refund is paid.

**If you decide about it:**

- **Which mistake is worse: to stop for nothing, or to miss the word that mattered?** On watch at night it is worse to miss it. In a team of agents it is often worse to stop.
- **From which second on is it too late for my user?** *To find out:* watch five people. Note when they repeat themselves, press again, or leave. That second is the border, not the average of the model.
- **What does a late answer cost, and what does a lost thought cost?** *To find out:* put both into the same unit, money or minutes, for one real week.

### From the dots to a decision

![A path: do you need a reply now, stop it; the old work or both, let it finish; then count your seconds and see which thinking level fits; if it is not in time, change something and measure again](gallery/decision.svg)

*To see:* Begin at the top with the person, not with the program.

**Begin this afternoon, without our programs.** Take a stopwatch and your own product. Cut in ten times, early and late, and write down when you had what you needed. If that surprises you, go on with the five steps. Take over the method, not our seconds: another model, task or voice gives other ones.

1. **What does the person need?** The reply, the old work, or both ([question 5](#5-how-long-until-i-get-what-i-want)).
2. **How many seconds will they wait?** Watch them or ask them, and write the number down before you measure.
3. **Measure your own task,** first undisturbed, ten times. Then cut in early, halfway and late, with stopping and with letting it finish, five times each. That makes 30 more runs. It is a first look, not a proof.
4. **Take the choice where at least four of five runs are in time.** If the dots of both choices overlap, take the simpler one. If you need nine of ten, five runs are too few: make at least 20 for the choice that you want to take.
5. **Is a lost thought expensive?** Then test working notes, a second agent, or a message that waits.

**A price that your program already knows.** If you need the reply and the work, stopping cost about as many extra seconds as the agent had already been thinking. With Opus 5.6 at medium: 7 seconds of thinking, about 7 seconds extra. For Opus 5.6 our formula says so at every level and moment; single runs scatter by several seconds around it. For Sonnet 5.6 it was rather three quarters of that time. For Haiku 5.5 at low it is wrong, and at its other levels the times jump about too much to tell. It is the lost work of [question 6](#6-is-its-work-lost), said as a price, and we saw it only after we had the data. A program knows how long its agent has been thinking. So it could offer a button that knows: "Answer now, and it starts again" or "Wait, and you get both". Whether people choose better with it is a question worth testing.

### Seven more scenes, to look up

From the one with the most haste to the one with the least. What we said above holds here too: ideas, not tests, and the time is our judgement. Only programming is real, we work like that every day. The borders are examples, to be fixed before the first run. Haiku 5.5 is not in the counts: only 35 of its 57 stopped runs replied within 10 seconds.

![A player and a companion that thinks, in front of a monster](gallery/scene-game.svg)

*To see:* Half a second. The blue line begins too late here as well.

**In a game.** A companion thinks out a plan, and the player shouts: "Forget it, run!" In online games a delay in the network [begins to hurt](https://ftp.cs.wpi.edu/pub/techreports/pdf/06-13.pdf) at a tenth of a second to one second, depending on the kind of game. Our quickest stopped reply took about 1.5 seconds. So the game starts the running, and the model only finds the words. Nobody comes to harm, so this is a good place to begin. *Find out first:* measure the time to the first movement and to the first word.

![A customer on the phone, an agent with a headset, and two parcels, A and B](gallery/scene-phone.svg)

*To see:* Four seconds: 84 of the 116 stopped replies were in time. From low to high thinking it was 62 of 69, at xhigh and max 22 of 47.

**On the phone with a customer.** The agent checks a refund, and the caller says that they meant the other order. The haste is not only in the answer: the correction must be heard before the money goes out. In [one study](https://arxiv.org/abs/2507.22352) with talking agents, a wait of more than 4 seconds was less bearable, and small filler words helped. *Find out first:* make the same correction early, halfway and late, and count the results that still use the old order. *Then decide:* one wrong order in the test is enough, and the agent must say the order number back before it acts. No wrong order in a few runs does not prove that it is safe.

![A car on the road, and a sign for a petrol station](gallery/scene-car.svg)

*To see:* Five seconds: 102 of the 116 stopped replies were in time.

**In the car.** The assistant works out a new route, and the driver asks for a petrol station. The next exit comes closer while the agent thinks. *Find out first:* ask early, halfway and late in the planning, once with stopping and once with letting it finish, in a simulator. *Then decide:* say how many seconds the driver has, for example 5, and take the highest thinking level at which nine of ten replies are in time. If none is, a second, small agent answers while the first one plans on.

![A cook, a pan with onions, and an agent on a tablet](gallery/scene-kitchen.svg)

*To see:* Ten seconds: 114 of the 116 stopped replies were in time.

**In the kitchen.** The assistant rewrites a recipe for six people, and the cook asks about the onions. The question is small and urgent; the work is long and is not. *Find out first:* compare three ways: stop it, let it finish, or let a second agent answer. *Then decide:* if the second agent is as quick and the recipe comes no later, use two agents.

![An agent at night in front of servers, and an alarm bell](gallery/scene-night.svg)

*To see:* It must hear at once, but only some of the words.

**On watch at night.** An agent looks for the cause of a fault in a computer system, and twenty more alarms come in. Here hearing and replying come apart: a serious alarm must be heard at once, but finding the cause may take minutes. If every alarm stops the agent, it starts again twenty times. If none may, it misses the fire. *Find out first:* play the same alarms three times: each one stops it, all wait, or only the serious ones stop it. *Then decide:* which kinds of alarm may stop it.

![A person at a laptop on which an agent works out a change](gallery/scene-programming.svg)

*To see:* A minute is enough for a reply. What counts is that the right words stop it.

**Programming with an agent.** The agent works out a change to a program, and the person writes: "Use the other file." This one, too, is real: we work like that every day. If the remark changes the task, every further second of the old thought is wasted. If it is only a question, stopping throws good work away. *Find out first:* send both kinds, a correction and a side question, at the same moments, and count time, tokens and whether the tests of the program still pass. *Then decide:* which kind stops the agent, and which one waits.

![Three agents at a table; one has found a mistake](gallery/scene-team.svg)

*To see:* Minutes: letting it finish is nearly always in time.

**A team of agents.** One agent finds a mistake and wants to tell another, who is deep in a thought. Every stop throws a thought away and costs up to a whole task in tokens. With many messages, an agent may never finish. *Find out first:* send one, two and three messages in a row, and count time and tokens until the work is complete. *Then decide:* from how many seconds of thinking on a message has to wait. Only "your work is not needed any more" always stops.

## 10. What do we not know yet?

We did none of the work below, and nothing here says how it would turn out. The open questions stand in the same order as the map of [question 9](#9-where-can-i-use-this): first hearing, then replying, then the lost work, and last whether all this holds elsewhere.

![Four rows, each with what we know and what is open. Hearing: a stop arrives after 0.2 to 1.3 seconds; open: which words should stop it. Replying: about 3 seconds if stopped, 8 if it finishes; open: does a small sign make waiting easier. Lost work: a stopped thought is mostly lost; open: can notes save it. Elsewhere: three models, one tool; open: real work and real voices](gallery/open.svg)

*To see:* On the left what our runs say, on the right what they leave open.

**If we could do only three, we would take these first:**

1. **Does the agent know when to stop?** If the wrong words stop it, being quick does not help. In our runs we always decided it for the agent.
2. **Does a correction get through?** It may well be a common reason to cut in, and we never tested it.
3. **Does a second agent really help?** We recommend it ourselves, without having tried it.

**Whatever you test, think of two things:**

- **What should be measured?** Three clocks instead of one: when it heard, when it replied, and when the right result was there. And the mistakes: stopped for nothing, or missed a real stop.
- **Where are the people?** In our runs a program cut in, and nobody waited. How long a wait feels, only people can tell.

### What must it hear?

**Does the agent know when to stop?** *Why:* in our runs we always decided it for the agent. *How:* say sentences of both kinds, urgent and not, at the same moments, and count the stops for nothing and the missed ones. *What it could show:* whether the model, a small program or the person should decide.

**A correction in the middle.** *Why:* it may well be a common reason to cut in, and we tested only questions and "leave that". *How:* change one number of the task at the same moments, once with stopping and once with letting it finish, and count the runs whose result uses the new number. *What it could show:* whether stopping saves time when the old thought is wrong anyway, and whether the correction gets through.

**Until when does a correction still help?** *Why:* we cut into thoughts, not into actions. *How:* give a task with one step that cannot be taken back, and correct it before and after that step. *What it could show:* when an agent must ask first.

### How long may the reply take?

**Does a sign that you were heard make waiting easier?** *Why:* perhaps people need the "hm" within a second and the answer later. *How:* let people wait equally long with and without the sign; ask them, and count how often they repeat themselves. *What it could show:* whether a slower, better model is fine if something small answers at once.

**What does a second agent cost?** *Why:* we recommend it above and never tried it. *How:* compare one agent that does everything with one that talks and has a helper; count seconds, tokens, and what gets lost between the two. *What it could show:* whether our own advice holds.

**Can the time you have choose the thinking level?** *Why:* today the level is fixed before anybody knows how much haste there is. *How:* tell the agent "you have 5 seconds" or "you have until tomorrow", and measure whether it keeps to it. *What it could show:* whether one setting in seconds could replace five levels.

**Does it help to show the price?** *Why:* the program knows how long the agent has been thinking, and the person does not. *How:* let people choose between "answer now" and "let it finish", with and without the price in seconds, and count the choices that they regret. *What it could show:* whether a button that knows is better than a program that chooses by itself.

### Can the lost work be saved?

**Working notes.** *Why:* an interruption costs the unfinished thought. *How:* let half of the agents write short notes while they work, and cut in at the same moments. *What it could show:* whether notes save time after the cut, and what they cost when nobody cuts in.

**Other moments, and a second interruption.** *Why:* we measured cutting in while it writes or runs a command only with one model at one level. *How:* give these moments as many runs as the thinking had here, and cut in a second time in some of them. *What it could show:* where an interruption is cheap.

### Does it hold elsewhere?

**Real tasks instead of puzzles.** *Why:* our tasks were pure thinking with one right answer. *How:* the same interruptions while an agent writes, does research or changes code, with a check of the result that is fixed beforehand. *What it could show:* whether work that already stands in a file survives an interruption better than a thought.

**Real conversations.** *Why:* a printed line stood in for the voice. *How:* use a real voice, and several agents who share one line. *What it could show:* whether the waits still hold when speaking and listening take time too.

**Long sessions.** *Why:* all our sessions were very young. *How:* the same interruptions after an hour of work, with a long history behind them. *What it could show:* whether the first word takes longer, and whether the model still decides well about its old work.

**Which sentence of the note helps?** *Why:* we tested only the whole note against bare words. *How:* leave out one of its sentences at a time, with many Haiku 5.5 runs, and try a question without the word "Wait". *What it could show:* the shortest note that keeps Haiku 5.5 at work.

**More runs for the rough parts.** *Why:* the verdict on lost work leans on the latest moment. *How:* more stopped runs before 3/4, and more undisturbed ones, above all for Sonnet 5.6 at xhigh and max. *What it could show:* whether "mostly lost" stands without the latest moment, and without hanging on one run for Opus 5.6.

### What others found

We looked for related work only after our own runs, with two searches; there is surely more.

- **[Are Large Reasoning Models Interruptible?](https://arxiv.org/abs/2510.11713)** (Wu and others, 2026) cuts into the thinking of open models and lets them go on from the unfinished thought. News that comes late in the thinking can lower the share of right answers by up to 60 %.
- **[When Users Change Their Mind](https://arxiv.org/abs/2604.00892)** (Zou and others, 2026, preprint) adds, corrects or takes back a wish between the steps of a web task. When agents succeeded, they often used what they had already done. That is no contradiction to our lost work: there the finished steps stay, and we cut into a thought that was not saved.
- **[InterventionBench](https://aclanthology.org/2026.findings-emnlp.698/)** (2026) changes the goal in the middle of a task, 2,250 times. For its twelve agents, adding a wish was harder than swapping or dropping one: they often did the new part and left the old one unfinished.
- **[IHBench](https://arxiv.org/abs/2606.19595)** (Salimi and others, 2026) looks at voice agents after an interruption: do they take in the correction and go on at the right place?

**What we add:** these four mainly ask whether the agent still does the right thing. We ask how long a person waits, for six ways to cut in and five thinking levels. For corrections, which we did not test, start with them.

### If we did it again

One experiment instead of two, in this order: **a small trial, many undisturbed runs, a plan that a second reader has checked and that was tried on invented data, one mixed round, and a test of the forecasts for each model.** None of it was tried in this form. The reasons are our own mistakes:

- **Cut in at different moments from the start.** The first 450 runs all cut in after about four seconds. So they could not show whether the work was lost. One mixed experiment after a small trial of the tools could have answered both questions.
- **First measure well how long a task takes undisturbed.** Sonnet 5.6 had only two runs per task at each level. At xhigh and max they were too quick, so its delays there are probably too high. More undisturbed runs first would show how far they lie apart, before anything is compared with them.
- **Test the counting program against the plan.** Before the big round, make one invented run for each rule of the plan and see whether the program treats it as the rule says. We had tried our comparison on invented numbers, but not rule by rule. So a forgotten rule stayed hidden until after the result, and the verdict for Opus 5.6 hangs on it.
- **One rule for each question, checked by a second reader.** Two sentences of our plan contradicted each other, and we noticed it only afterwards.
- **Plan the note as a question of its own.** We saw its effect on Haiku 5.5 on the way. A planned test would say beforehand what counts as giving up, and how many runs it needs.
- **Fewer kinds of runs for Haiku 5.5, and more repeats.** The same task at xhigh took Haiku 5.5 about 38 seconds once and 79 the next time, and nobody had cut in. More repeats of fewer combinations would show how wide its times really spread.

## At the back

Details for readers who want to check the work or build on it.

### Look up your own seconds

How sure is each number, and what are the seconds for your own model, thinking level and way to cut in? Two more pictures only repeat what is above, so they are links: [the budget for each of the six ways](gallery/budget-six.svg), and [early or late, measured, for all three models](gallery/early-late-measured.svg).

#### All six ways, every model and level

![All six ways in at every model and level: how long you wait, and how much later the work is finished](gallery/six-ways.svg)

*To see:* The large difference is between the three ways on the left, which stop the agent, and the three on the right, which let it finish.

Each field rests on about four runs of its own; the formula lets the others help. Differences under a third may be chance.

#### A reply

**The seconds with their ranges,** for a cut at half of the task, calculated by the formula. In brackets stands the range in which the true value probably lies (95 %). **Haiku 5.5's numbers are only rough hints.**

| Model | Level | Stop it: first word of a reply | Let it finish: first word of a reply |
|---|---|---|---|
| Opus 5.6 | low | 2.8 (2.6 to 3.1) | 8.2 (7.2 to 9.1) |
| Opus 5.6 | medium | 3.1 (2.8 to 3.3) | 8.2 (7.2 to 9.2) |
| Opus 5.6 | high | 3.1 (2.8 to 3.3) | 10.3 (9.1 to 11.5) |
| Opus 5.6 | xhigh | 3.2 (2.9 to 3.4) | 12.4 (10.8 to 14.1) |
| Opus 5.6 | max | 4.0 (3.7 to 4.3) | 23.9 (20.6 to 27.2) |
| Sonnet 5.6 | low | 2.8 (2.4 to 3.3) | 7.1 (5.1 to 9.1) |
| Sonnet 5.6 | medium | 2.6 (2.1 to 3.0) | 10.0 (8.1 to 12.0) |
| Sonnet 5.6 | high | 3.6 (3.1 to 4.3) | 12.0 (9.3 to 14.8) |
| Sonnet 5.6 | xhigh | 4.1 (3.5 to 4.8) | 21.3 (17.5 to 25.1) |
| Sonnet 5.6 | max | 5.9 (5.0 to 7.0) | 38.1 (30.9 to 45.4) |
| Haiku 5.5 | low | 3.0 (1.6 to 5.7) | 14.7 (10.0 to 19.3) |
| Haiku 5.5 | medium | 3.4 (1.7 to 6.8) | 12.1 (6.4 to 17.7) |
| Haiku 5.5 | high | 8.9 (4.3 to 18.2) | 17.7 (11.8 to 23.5) |
| Haiku 5.5 | xhigh | 11.1 (6.1 to 20.2) | 26.4 (20.3 to 32.4) |
| Haiku 5.5 | max | 19.2 (10.4 to 35.5) | 56.7 (44.0 to 69.5) |

#### The old work

**How much later the old work is complete than without the interruption,** in seconds, for a cut at half, calculated by the formula. This part of the formula was not tested on new runs. "May be zero" means that we cannot show any delay.

| Model | Level | Stop it: later by | Stopped runs without a right result | Let it finish: later by |
|---|---|---|---|---|
| Opus 5.6 | low | 8 (7 to 9) | 0 of 12 | may be zero |
| Opus 5.6 | medium | 8 (7 to 10) | 0 of 12 | may be zero |
| Opus 5.6 | high | 9 (8 to 10) | 0 of 11 | may be zero |
| Opus 5.6 | xhigh | 11 (9 to 12) | 0 of 11 | may be zero |
| Opus 5.6 | max | 25 (22 to 29) | 0 of 12 | may be zero |
| Sonnet 5.6 | low | 7 (5 to 9) | 0 of 12 | may be zero |
| Sonnet 5.6 | medium | 8 (6 to 10) | 0 of 11 | may be zero |
| Sonnet 5.6 | high | 12 (10 to 15) | 0 of 11 | may be zero |
| Sonnet 5.6 | xhigh * | 19 (16 to 22) | 0 of 12 | 9 (4 to 13) |
| Sonnet 5.6 | max * | 33 (27 to 40) | 0 of 12 | 10 (1 to 19) |
| Haiku 5.5 | low | may be zero | 4 of 12 | may be zero |
| Haiku 5.5 | medium | 13 (7 to 19) | 5 of 11 | may be zero |
| Haiku 5.5 | high | 11 (5 to 18) | 2 of 10 | may be zero |
| Haiku 5.5 | xhigh | 26 (19 to 34) | 2 of 12 | may be zero |
| Haiku 5.5 | max | 51 (37 to 65) | 0 of 12 | may be zero |

\* Probably too high, by about 3 to 10 seconds. The reason stands in [question 7](#7-can-i-trust-it).

"Without a right result" are 12 runs that gave the task up and one that calculated wrongly. The seconds beside them count only the other runs.

#### Both

**How many seconds longer stopping takes until everything is done,** with the 95 % range, calculated by a formula of the same kind. A minus means that stopping is quicker. Grey, with a question mark: the range includes zero, so we cannot tell the two apart.

| Model | Level | Cut in at 1/8 | at 1/4 | at 1/2 | at 3/4 |
|---|---|---|---|---|---|
| Opus 5.6 | low | 1.6 (0.2 to 3.0) | 3.0 (1.7 to 4.3) | 5.7 (4.4 to 7.0) | 8.4 (6.8 to 10) |
| Opus 5.6 | medium | 2.2 (0.6 to 3.7) | 3.7 (2.3 to 5.1) | 6.7 (5.3 to 8.1) | 9.7 (8.0 to 11) |
| Opus 5.6 | high | 1.8 (-0.0 to 3.5) ? | 3.5 (1.9 to 5.1) | 7.0 (5.4 to 8.6) | 10 (8.4 to 13) |
| Opus 5.6 | xhigh | 1.9 (-0.4 to 4.1) ? | 4.2 (2.1 to 6.2) | 8.8 (6.6 to 11) | 13 (11 to 16) |
| Opus 5.6 | max | 7.6 (2.8 to 12) | 13 (8.1 to 17) | 22 (18 to 27) | 32 (27 to 38) |
| Sonnet 5.6 | low | 1.8 (-0.6 to 4.3) ? | 3.1 (0.9 to 5.4) | 5.8 (3.3 to 8.2) | 8.4 (5.0 to 12) |
| Sonnet 5.6 | medium | 0.2 (-2.8 to 3.1) ? | 1.5 (-1.1 to 4.2) ? | 4.3 (1.6 to 7.0) | 7.1 (3.6 to 11) |
| Sonnet 5.6 | high | 2.6 (-1.0 to 6.2) ? | 4.3 (0.9 to 7.6) | 7.6 (4.1 to 11) | 11 (6.4 to 15) |
| Sonnet 5.6 | xhigh | -0.5 (-5.6 to 4.6) ? | 1.5 (-3.2 to 6.2) ? | 5.5 (0.8 to 10) | 9.5 (3.8 to 15) |
| Sonnet 5.6 | max | 1.6 (-8.1 to 11) ? | 5.9 (-3.0 to 15) ? | 15 (5.3 to 24) | 23 (12 to 35) |
| Haiku 5.5 | low | -8.2 (-14 to -2.8) | -5.7 (-11 to -0.7) | -0.7 (-6.0 to 4.5) ? | 4.3 (-2.4 to 11) ? |
| Haiku 5.5 | medium | 4.9 (-2.5 to 12) ? | 8.1 (1.1 to 15) | 14 (7.1 to 22) | 21 (12 to 30) |
| Haiku 5.5 | high | 0.6 (-7.7 to 8.8) ? | 4.7 (-2.8 to 12) ? | 13 (5.3 to 20) | 21 (11 to 31) |
| Haiku 5.5 | xhigh | 6.1 (-3.7 to 16) ? | 10 (1.1 to 19) | 18 (9.3 to 27) | 26 (16 to 36) |
| Haiku 5.5 | max | 8.0 (-10 to 26) ? | 17 (0.7 to 33) | 35 (18 to 51) | 53 (31 to 74) |

- **Only for Haiku 5.5 at low, cut in early, stopping is quicker.** But 4 of its 12 stopped runs brought no right result, and the seconds leave those out.
- **This formula has not passed a real test.** We tried it on the 40 extra runs only after we had seen everything. For Haiku 5.5 alone it would have failed.
- The program is `kit/goals.py`, and all its numbers, for all three wishes and all six ways, are in [results/goals.json](results/goals.json).

### The nine design choices

*Design of experiments* is the craft of choosing combinations so that few runs answer many questions. The plan of the big experiment made nine choices. The whole plan is in [plan-doe.md](plan-doe.md); the plan of the first tests is in [plan.md](plan.md).

| Choice | What we chose | Why | Source |
|---|---|---|---|
| 1. What do we want to know? | Is the work lost? How long is the wait if the agent may finish? | A design made by a program answers only what was written down before | [NIST handbook, 5.5.2.1](https://www.itl.nist.gov/div898/handbook/pri/section5/pri521.htm) |
| 2. What would show that work is lost? | Early and late cuts, measured in seconds and in tokens | At one single moment, "starts again" and "goes on slowly" look the same | our own reasoning |
| 3. What changes from run to run? | Seven things, all together | Every run then counts for each of the seven | [Collins, Dziak and Li 2009](https://pmc.ncbi.nlm.nih.gov/articles/PMC2796056/) |
| 4. When do we cut in? | After a share of the task, not after fixed seconds | Four seconds is most of the sum for Sonnet 5.6 at low (5.1 seconds), and a tenth of it for Opus 5.6 at max (38.5 seconds) | [Cheng, Wu and Huwang 2006](https://arxiv.org/pdf/math/0702862), [Goos and Jones 2019](https://repository.uantwerpen.be/docman/irua/056e33/160394_2019_10_25.pdf) |
| 5. How do we avoid a finding that holds for one task only? | Three tasks and three wordings, spread evenly | Repeating one sentence more often does not help against an odd sentence | [Messing 2026, preprint](https://arxiv.org/html/2604.11581v3), for the wordings |
| 6. Which combinations run? | 360 of 4,320, chosen by a program | The effects can be told apart as sharply as possible | [NIST handbook, 5.5.2.1](https://www.itl.nist.gov/div898/handbook/pri/section5/pri521.htm) |
| 7. How do we calculate? | One formula with corrections for things that act together | Single effects and pairs must stay separable | [NIST handbook, 5.3.3.4.4](https://www.itl.nist.gov/div898/handbook/pri/section3/pri3344.htm) |
| 8. When may we say "lost"? | Borders at -0.4 and -0.6, fixed before the runs | Whoever sees the numbers first finds a reason for any answer | our own judgement |
| 9. How many rounds? | Four, with a stop after the second: 96, 90, 375 and 40 runs, each round in mixed order | The first rounds tell how long a task takes and how many runs are needed | [NIST handbook, 5.1.3](https://www.itl.nist.gov/div898/handbook/pri/section1/pri13.htm); for the order [Duplyakin and others 2023](https://www.usenix.org/conference/atc23/presentation/duplyakin) |

### The trial before the big experiment

The trial had 96 runs, and 10 more only to try things out. Its numbers are not in the results. All 96 runs reached the right result.

- **Are 360 runs enough?** By our rule yes, but narrowly. A typical run lay 14 % off its middle; the border was 15 %. The trial used only 24 runs for this, so the true value may lie anywhere between about 11 and 26 %.
- **Do all six ways work?** Yes, in all 12 runs made for this. One answer was written but not spoken.
- **One task went out.** A seating puzzle took Opus 5.6 about 13 seconds at every level, so more thinking hardly made it longer. We decided that after we had seen the data.
- **One hole was closed.** The task stood in the first message, so an agent could think ahead before the clock started. In the first tests Haiku 5.5 did so in 39 of its 175 runs, Opus 5.6 and Sonnet 5.6 never. In the big experiment the task arrives only after "I am starting".

Then came the 90 undisturbed runs, two for each task, model and level:

![Seconds for each of three tasks, model and thinking level, two runs each, when nobody interrupts](gallery/undisturbed.svg)

*To see:* Two dots of the same colour in one line are the same task twice; with Haiku 5.5 they often lie far apart.

89 of these 90 runs reached the right result. One Haiku 5.5 run was still calculating when we stopped watching.

### Which combinations ran

**First tests.** Every combination has five runs.

| | 450 runs | 120 runs | 75 runs |
|---|---|---|---|
| Model | Opus 5.6, Sonnet 5.6, Haiku 5.5 | Opus 5.6 | Opus 5.6, Sonnet 5.6, Haiku 5.5 |
| Thinking level | all five | medium | all five |
| Way in | the three that stop the agent | all six | none |
| What the agent is doing | thinking, for about four seconds | nothing, thinking, writing, running a command | the same sum, undisturbed |
| What somebody says | "Wait, how far are you?" or "No, leave that" | "What is 7 times 8?" | nothing |
| Combinations | 3 × 5 × 3 × 2 = 90 | 6 × 4 = 24 | 3 × 5 = 15 |

For the 450 there were 454 runs. Four did not count and were made again: in three the message did not arrive, in one the model had finished before.

**Big experiment.** Every chosen combination ran once.

| What changes | Versions |
|---|---|
| Model | Opus 5.6, Sonnet 5.6, Haiku 5.5 |
| Thinking level | low, medium, high, xhigh, max |
| Way in | all six |
| Moment | after 1/8, 1/4, 1/2 or 3/4 of the usual time |
| Text around the words | none (bare), or the note |
| Question | about the work, or not, each in three wordings |
| Task | the multiplication, the walk, the route |

![The possible combinations as small squares; the 360 chosen ones are filled](gallery/plan-chosen.svg)

*To see:* Most squares are empty, but every row, every way and every moment has many filled ones.

In 14 of the 360 runs the agent had already finished when we wanted to cut in, all at the moment 3/4. The other 346 were interrupted. 5 of 380 attempts failed for technical reasons and were made again; all are kept in the file.

**Nine recordings have no session log and no row in the results:** five in `recordings/big-main` and four in `recordings/big-main2`. Each of these runs was made again in a later part, and counts there. The five were the last ones started in their part. So the program was probably stopped while they were running, but that is written down nowhere.

### Formula and forecast details

For the wait after a stop, the formula is a multiplication:

> seconds = typical wait × factor of the level × factor of the way in × factor of the moment × ... × corrections for things that act together

A factor of 1 changes nothing; 1.24 means 24 % longer. If the agent may finish, the wait is the rest of the task and then the answer. There the formula is a straight line over the moment. The same holds for how much later the work is finished.

![The formula on two real examples, next to the five real runs of each](gallery/formula.svg)

*To see:* Each blue box is one factor; the green line is what the formula says, and the dots are the real runs. This example uses the 150 first runs of Opus 5.6 and Sonnet 5.6 with the question.

- **The pass mark** was fixed before: the typical miss may be at most one and a half times the typical difference between two real runs of the same combination. If the formula had failed, we would show only what was measured.
- **The planned test over all 20 combinations:** 16 % typical miss, 12 % between two real runs, so about 18 % was allowed. Passed.
- **Our ranges:** 35 of 39 real waits lie inside; it should have been about 37. Three of the four outside are Haiku 5.5, one is Sonnet 5.6.
- **One wait is missing:** Sonnet 5.6 wrote its answer but never spoke it. Counted as an endless wait, the test still passes.
- **The forecasts are older than the correction for the forgotten rule** in question 7. We left them as they were.
- **The check with the ways that let the agent finish:** the line must fall, and it does. Over all three models together, as the plan fixed it, the slope is -0.91 (-1.07 to -0.75). For Sonnet 5.6 alone it falls less clearly, -0.59 (-0.92 to -0.26), so for Sonnet 5.6 this check is weaker.
- **Slopes in tokens instead of seconds:** Opus 5.6 -0.02 (-0.14 to 0.11), Sonnet 5.6: 0.17 (-0.09 to 0.42), Haiku 5.5: 0.06 (-0.20 to 0.32).

### Sources

- [Collins, Dziak and Li 2009](https://pmc.ncbi.nlm.nih.gov/articles/PMC2796056/): change everything together, so that every run counts for every factor.
- NIST/SEMATECH handbook: [5.5.2.1](https://www.itl.nist.gov/div898/handbook/pri/section5/pri521.htm), designs made by a program; [5.3.3.4.4](https://www.itl.nist.gov/div898/handbook/pri/section3/pri3344.htm), keeping effects apart; [5.1.3](https://www.itl.nist.gov/div898/handbook/pri/section1/pri13.htm), several rounds.
- [Goos and Jones 2019](https://repository.uantwerpen.be/docman/irua/056e33/160394_2019_10_25.pdf): combinations that cannot exist, such as cutting in after eight seconds when the answer is there after four.
- [Cheng, Wu and Huwang 2006](https://arxiv.org/pdf/math/0702862): let one value slide with another.
- [Duplyakin and others 2023](https://www.usenix.org/conference/atc23/presentation/duplyakin): why the order of runs should be mixed.
- [Messing 2026, preprint](https://arxiv.org/html/2604.11581v3): why more repeats do not help against one odd wording.
- Used here: Claude Code 2.1.358 on Linux, in the container, with the models `claude-opus-5-6`, `claude-sonnet-5-6` and `claude-haiku-5-5`.
