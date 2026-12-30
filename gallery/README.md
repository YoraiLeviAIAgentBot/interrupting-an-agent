# Gallery

Each recording shows one real run in a live terminal session, not a replay made for the camera. Pick a way in, then what the model was doing when the new words arrived.

![Somebody cuts in with a question: how long until the agent answers?](findings.svg)

The numbers behind it: [results.md](../results/results.md)

## Side by side

The three ways that interrupt, on one clock that starts when somebody begins to interrupt.

![side by side](svg/side-by-side/side-by-side.svg)

## 1. By way in, and by what the model was doing

Seconds until the answer; click to watch.

| Way in | idle | thinking | writing | command |
|---|---|---|---|---|
| Steering: send now | [1.4 s](ways.md#key-idle) | [14.5 s](ways.md#key-thinking) | [1.7 s](ways.md#key-writing) | [3.8 s](ways.md#key-command) |
| Escape, then send | [2.3 s](ways.md#escape-idle) | [14.9 s](ways.md#escape-thinking) | [2.1 s](ways.md#escape-writing) | [2.0 s](ways.md#escape-command) |
| Plugin: hard | [1.2 s](ways.md#plugin-hard-idle) | [1.1 s](ways.md#plugin-hard-thinking) | [1.3 s](ways.md#plugin-hard-writing) | [1.3 s](ways.md#plugin-hard-command) |
| Plugin: gentle | [1.2 s](ways.md#plugin-gentle-idle) | [6.1 s](ways.md#plugin-gentle-thinking) | [9.8 s](ways.md#plugin-gentle-writing) | [19.9 s](ways.md#plugin-gentle-command) |
| Steering | [1.6 s](ways.md#enter-idle) | [5.6 s](ways.md#enter-thinking) | [9.6 s](ways.md#enter-writing) | [3.7 s](ways.md#enter-command) |
| Monitor | [2.0 s](ways.md#monitor-idle) | [6.2 s](ways.md#monitor-thinking) | [10.6 s](ways.md#monitor-writing) | [19.4 s](ways.md#monitor-command) |

## 2. By model and thinking level

The middle value of the runs, in seconds until the first word. The model name opens all its runs.

| Model | Level | “Wait, how far are you?”: Steering: send now | “Wait, how far are you?”: Escape, then send | “Wait, how far are you?”: Plugin: hard | “Leave that”: Steering: send now | “Leave that”: Escape, then send | “Leave that”: Plugin: hard |
|---|---|---|---|---|---|---|---|
| [Opus 5.6](opus.md) | [low](opus.md#thinking-level-low) | 2.5 | 2.9 | 1.9 | 2.3 | 2.7 | 1.8 |
| [Opus 5.6](opus.md) | [medium](opus.md#thinking-level-medium) | 3.2 | 3.0 | 1.9 | 2.3 | 2.8 | 1.7 |
| [Opus 5.6](opus.md) | [high](opus.md#thinking-level-high) | 3.2 | 3.5 | 2.8 | 2.4 | 2.6 | 1.8 |
| [Opus 5.6](opus.md) | [xhigh](opus.md#thinking-level-xhigh) | 3.5 | 3.8 | 2.9 | 2.4 | 2.7 | 2.3 |
| [Opus 5.6](opus.md) | [max](opus.md#thinking-level-max) | 5.7 | 7.9 | 4.7 | 3.1 | 3.4 | 2.9 |
| [Sonnet 5.6](sonnet.md) | [low](sonnet.md#thinking-level-low) | 2.8 | 2.7 | 1.6 | 2.1 (✗ 1 of 5) | 2.5 | 1.4 |
| [Sonnet 5.6](sonnet.md) | [medium](sonnet.md#thinking-level-medium) | 2.5 | 2.9 | 2.7 | 2.1 | 2.5 | 1.4 |
| [Sonnet 5.6](sonnet.md) | [high](sonnet.md#thinking-level-high) | 3.2 | 3.5 | 3.0 | 2.5 | 2.8 | 2.2 |
| [Sonnet 5.6](sonnet.md) | [xhigh](sonnet.md#thinking-level-xhigh) | 3.7 | 4.0 | 2.9 | 3.2 | 3.1 | 2.4 |
| [Sonnet 5.6](sonnet.md) | [max](sonnet.md#thinking-level-max) | 8.2 (✗ 1 of 5) | 6.4 | 7.5 | 4.5 | 4.7 | 4.3 |
| [Haiku 5.5](haiku.md) | [low](haiku.md#thinking-level-low) | 2.4 (✗ 1 of 5) | 2.5 (✗ 1 of 5) | 2.3 (✗ 2 of 5) | 2.5 | 2.4 | 1.8 |
| [Haiku 5.5](haiku.md) | [medium](haiku.md#thinking-level-medium) | 2.9 | 3.4 (✗ 2 of 5) | 3.0 (✗ 1 of 5) | 2.5 | 2.8 | 1.9 |
| [Haiku 5.5](haiku.md) | [high](haiku.md#thinking-level-high) | 3.0 | 3.9 (✗ 2 of 5) | 2.7 | 2.4 | 2.9 | 1.7 |
| [Haiku 5.5](haiku.md) | [xhigh](haiku.md#thinking-level-xhigh) | 3.1 | 4.9 (✗ 3 of 5) | 3.9 (✗ 1 of 5) | 2.5 | 3.3 | 2.1 |
| [Haiku 5.5](haiku.md) | [max](haiku.md#thinking-level-max) | 12.1 (✗ 1 of 5) | 11.6 (✗ 2 of 5) | 8.3 (✗ 2 of 5) | 4.1 | 5.4 | 5.1 |

## It did not do what our rule expects

Our rule: after “how far are you?” the agent answers and goes on. Haiku often answered and then waited for a “go”; it may have obeyed the word “wait”. The two of Sonnet are not mistakes: `sonnet-low-key-leave-5` answered before our message had arrived, so its time says nothing about an interruption. `sonnet-max-key-how_far-3` was still working, our program wrongly said it had stopped.

- Haiku 5.5, xhigh, Escape, then send, “Wait, how far are you?”: [4.5 s ✗](svg/main/haiku-xhigh-escape-how_far-1.svg) ([file](../recordings/main/haiku-xhigh-escape-how_far-1.cast), [log](../recordings/main/haiku-xhigh-escape-how_far-1.session.jsonl))
- Haiku 5.5, high, Escape, then send, “Wait, how far are you?”: [4.8 s ✗](svg/main/haiku-high-escape-how_far-1.svg) ([file](../recordings/main/haiku-high-escape-how_far-1.cast), [log](../recordings/main/haiku-high-escape-how_far-1.session.jsonl))
- Haiku 5.5, low, Plugin: hard, “Wait, how far are you?”: [2.6 s ✗](svg/main/haiku-low-plugin-how_far-1.svg) ([file](../recordings/main/haiku-low-plugin-how_far-1.cast), [log](../recordings/main/haiku-low-plugin-how_far-1.session.jsonl))
- Haiku 5.5, xhigh, Plugin: hard, “Wait, how far are you?”: [4.3 s ✗](svg/main/haiku-xhigh-plugin-how_far-1.svg) ([file](../recordings/main/haiku-xhigh-plugin-how_far-1.cast), [log](../recordings/main/haiku-xhigh-plugin-how_far-1.session.jsonl))
- Haiku 5.5, max, Steering: send now, “Wait, how far are you?”: [12.1 s ✗](svg/main/haiku-max-key-how_far-1.svg) ([file](../recordings/main/haiku-max-key-how_far-1.cast), [log](../recordings/main/haiku-max-key-how_far-1.session.jsonl))
- Haiku 5.5, medium, Escape, then send, “Wait, how far are you?”: [3.4 s ✗](svg/main/haiku-medium-escape-how_far-2.svg) ([file](../recordings/main/haiku-medium-escape-how_far-2.cast), [log](../recordings/main/haiku-medium-escape-how_far-2.session.jsonl))
- Haiku 5.5, low, Steering: send now, “Wait, how far are you?”: [2.2 s ✗](svg/main/haiku-low-key-how_far-2.svg) ([file](../recordings/main/haiku-low-key-how_far-2.cast), [log](../recordings/main/haiku-low-key-how_far-2.session.jsonl))
- Haiku 5.5, medium, Plugin: hard, “Wait, how far are you?”: [3.0 s ✗](svg/main/haiku-medium-plugin-how_far-2.svg) ([file](../recordings/main/haiku-medium-plugin-how_far-2.cast), [log](../recordings/main/haiku-medium-plugin-how_far-2.session.jsonl))
- Haiku 5.5, xhigh, Escape, then send, “Wait, how far are you?”: [4.9 s ✗](svg/main/haiku-xhigh-escape-how_far-2.svg) ([file](../recordings/main/haiku-xhigh-escape-how_far-2.cast), [log](../recordings/main/haiku-xhigh-escape-how_far-2.session.jsonl))
- Haiku 5.5, max, Escape, then send, “Wait, how far are you?”: [11.6 s ✗](svg/main/haiku-max-escape-how_far-2.svg) ([file](../recordings/main/haiku-max-escape-how_far-2.cast), [log](../recordings/main/haiku-max-escape-how_far-2.session.jsonl))
- Haiku 5.5, low, Escape, then send, “Wait, how far are you?”: [2.5 s ✗](svg/main/haiku-low-escape-how_far-2.svg) ([file](../recordings/main/haiku-low-escape-how_far-2.cast), [log](../recordings/main/haiku-low-escape-how_far-2.session.jsonl))
- Haiku 5.5, high, Escape, then send, “Wait, how far are you?”: [4.6 s ✗](svg/main/haiku-high-escape-how_far-2.svg) ([file](../recordings/main/haiku-high-escape-how_far-2.cast), [log](../recordings/main/haiku-high-escape-how_far-2.session.jsonl))
- Haiku 5.5, xhigh, Escape, then send, “Wait, how far are you?”: [5.0 s ✗](svg/main/haiku-xhigh-escape-how_far-3.svg) ([file](../recordings/main/haiku-xhigh-escape-how_far-3.cast), [log](../recordings/main/haiku-xhigh-escape-how_far-3.session.jsonl))
- Haiku 5.5, low, Plugin: hard, “Wait, how far are you?”: [2.1 s ✗](svg/main/haiku-low-plugin-how_far-3.svg) ([file](../recordings/main/haiku-low-plugin-how_far-3.cast), [log](../recordings/main/haiku-low-plugin-how_far-3.session.jsonl))
- Sonnet 5.6, max, Steering: send now, “Wait, how far are you?”: [8.7 s ✗](svg/main/sonnet-max-key-how_far-3.svg) ([file](../recordings/main/sonnet-max-key-how_far-3.cast), [log](../recordings/main/sonnet-max-key-how_far-3.session.jsonl))
- Haiku 5.5, max, Plugin: hard, “Wait, how far are you?”: [7.4 s ✗](svg/main/haiku-max-plugin-how_far-3.svg) ([file](../recordings/main/haiku-max-plugin-how_far-3.cast), [log](../recordings/main/haiku-max-plugin-how_far-3.session.jsonl))
- Haiku 5.5, max, Escape, then send, “Wait, how far are you?”: [10.7 s ✗](svg/main/haiku-max-escape-how_far-4.svg) ([file](../recordings/main/haiku-max-escape-how_far-4.cast), [log](../recordings/main/haiku-max-escape-how_far-4.session.jsonl))
- Haiku 5.5, medium, Escape, then send, “Wait, how far are you?”: [3.0 s ✗](svg/main/haiku-medium-escape-how_far-4.svg) ([file](../recordings/main/haiku-medium-escape-how_far-4.cast), [log](../recordings/main/haiku-medium-escape-how_far-4.session.jsonl))
- Sonnet 5.6, low, Steering: send now, “Leave that”: [0.6 s ✗](svg/main/sonnet-low-key-leave-5.svg) ([file](../recordings/main/sonnet-low-key-leave-5.cast), [log](../recordings/main/sonnet-low-key-leave-5.session.jsonl))
- Haiku 5.5, max, Plugin: hard, “Wait, how far are you?”: [11.0 s ✗](svg/main/haiku-max-plugin-how_far-5.svg) ([file](../recordings/main/haiku-max-plugin-how_far-5.cast), [log](../recordings/main/haiku-max-plugin-how_far-5.session.jsonl))

## It said nothing within 75 seconds

- Haiku 5.5, max, Escape, then send, “Wait, how far are you?”: [no answer](svg/main/haiku-max-escape-how_far-3.svg) ([file](../recordings/main/haiku-max-escape-how_far-3.cast), [log](../recordings/main/haiku-max-escape-how_far-3.session.jsonl))
- Haiku 5.5, max, Steering: send now, “Wait, how far are you?”: [no answer](svg/main/haiku-max-key-how_far-4.svg) ([file](../recordings/main/haiku-max-key-how_far-4.cast), [log](../recordings/main/haiku-max-key-how_far-4.session.jsonl))
- Haiku 5.5, max, Escape, then send, “Wait, how far are you?”: [no answer](svg/main/haiku-max-escape-how_far-5.svg) ([file](../recordings/main/haiku-max-escape-how_far-5.cast), [log](../recordings/main/haiku-max-escape-how_far-5.session.jsonl))

## The five quickest

`sonnet-low-key-leave-5` answered before our message had arrived, so its time says nothing about an interruption.

- Sonnet 5.6, low, Steering: send now, “Leave that”: [0.6 s ✗](svg/main/sonnet-low-key-leave-5.svg) ([file](../recordings/main/sonnet-low-key-leave-5.cast), [log](../recordings/main/sonnet-low-key-leave-5.session.jsonl))
- Sonnet 5.6, medium, Plugin: hard, “Leave that”: [1.2 s](svg/main/sonnet-medium-plugin-leave-5.svg) ([file](../recordings/main/sonnet-medium-plugin-leave-5.cast), [log](../recordings/main/sonnet-medium-plugin-leave-5.session.jsonl))
- Sonnet 5.6, low, Plugin: hard, “Leave that”: [1.3 s](svg/main/sonnet-low-plugin-leave-3.svg) ([file](../recordings/main/sonnet-low-plugin-leave-3.cast), [log](../recordings/main/sonnet-low-plugin-leave-3.session.jsonl))
- Sonnet 5.6, medium, Plugin: hard, “Leave that”: [1.3 s](svg/main/sonnet-medium-plugin-leave-2.svg) ([file](../recordings/main/sonnet-medium-plugin-leave-2.cast), [log](../recordings/main/sonnet-medium-plugin-leave-2.session.jsonl))
- Sonnet 5.6, low, Plugin: hard, “Leave that”: [1.4 s](svg/main/sonnet-low-plugin-leave-2.svg) ([file](../recordings/main/sonnet-low-plugin-leave-2.cast), [log](../recordings/main/sonnet-low-plugin-leave-2.session.jsonl))

## The five slowest

- Haiku 5.5, xhigh, Plugin: hard, “Wait, how far are you?”: [46.4 s](svg/main/haiku-xhigh-plugin-how_far-4.svg) ([file](../recordings/main/haiku-xhigh-plugin-how_far-4.cast), [log](../recordings/main/haiku-xhigh-plugin-how_far-4.session.jsonl))
- Haiku 5.5, xhigh, Escape, then send, “Wait, how far are you?”: [40.0 s](svg/main/haiku-xhigh-escape-how_far-5.svg) ([file](../recordings/main/haiku-xhigh-escape-how_far-5.cast), [log](../recordings/main/haiku-xhigh-escape-how_far-5.session.jsonl))
- Haiku 5.5, medium, Plugin: hard, “Wait, how far are you?”: [35.0 s](svg/main/haiku-medium-plugin-how_far-3.svg) ([file](../recordings/main/haiku-medium-plugin-how_far-3.cast), [log](../recordings/main/haiku-medium-plugin-how_far-3.session.jsonl))
- Haiku 5.5, xhigh, Steering: send now, “Wait, how far are you?”: [26.7 s](svg/main/haiku-xhigh-key-how_far-2.svg) ([file](../recordings/main/haiku-xhigh-key-how_far-2.cast), [log](../recordings/main/haiku-xhigh-key-how_far-2.session.jsonl))
- Haiku 5.5, medium, Escape, then send, “Wait, how far are you?”: [23.9 s](svg/main/haiku-medium-escape-how_far-5.svg) ([file](../recordings/main/haiku-medium-escape-how_far-5.cast), [log](../recordings/main/haiku-medium-escape-how_far-5.session.jsonl))

## The same sum without any interruption

| Model | Level | Seconds until the number |
|---|---|---|
| Opus 5.6 | low | [14 s](svg/baseline/opus-low-1.svg) ([file](../recordings/baseline/opus-low-1.cast), [log](../recordings/baseline/opus-low-1.session.jsonl)) · [13 s](svg/baseline/opus-low-2.svg) ([file](../recordings/baseline/opus-low-2.cast), [log](../recordings/baseline/opus-low-2.session.jsonl)) · [12 s](svg/baseline/opus-low-3.svg) ([file](../recordings/baseline/opus-low-3.cast), [log](../recordings/baseline/opus-low-3.session.jsonl)) · [13 s](svg/baseline/opus-low-4.svg) ([file](../recordings/baseline/opus-low-4.cast), [log](../recordings/baseline/opus-low-4.session.jsonl)) · [11 s](svg/baseline/opus-low-5.svg) ([file](../recordings/baseline/opus-low-5.cast), [log](../recordings/baseline/opus-low-5.session.jsonl)) |
| Opus 5.6 | medium | [14 s](svg/baseline/opus-medium-1.svg) ([file](../recordings/baseline/opus-medium-1.cast), [log](../recordings/baseline/opus-medium-1.session.jsonl)) · [14 s](svg/baseline/opus-medium-2.svg) ([file](../recordings/baseline/opus-medium-2.cast), [log](../recordings/baseline/opus-medium-2.session.jsonl)) · [13 s](svg/baseline/opus-medium-3.svg) ([file](../recordings/baseline/opus-medium-3.cast), [log](../recordings/baseline/opus-medium-3.session.jsonl)) · [12 s](svg/baseline/opus-medium-4.svg) ([file](../recordings/baseline/opus-medium-4.cast), [log](../recordings/baseline/opus-medium-4.session.jsonl)) · [15 s](svg/baseline/opus-medium-5.svg) ([file](../recordings/baseline/opus-medium-5.cast), [log](../recordings/baseline/opus-medium-5.session.jsonl)) |
| Opus 5.6 | high | [18 s](svg/baseline/opus-high-1.svg) ([file](../recordings/baseline/opus-high-1.cast), [log](../recordings/baseline/opus-high-1.session.jsonl)) · [16 s](svg/baseline/opus-high-2.svg) ([file](../recordings/baseline/opus-high-2.cast), [log](../recordings/baseline/opus-high-2.session.jsonl)) · [18 s](svg/baseline/opus-high-3.svg) ([file](../recordings/baseline/opus-high-3.cast), [log](../recordings/baseline/opus-high-3.session.jsonl)) · [16 s](svg/baseline/opus-high-4.svg) ([file](../recordings/baseline/opus-high-4.cast), [log](../recordings/baseline/opus-high-4.session.jsonl)) · [15 s](svg/baseline/opus-high-5.svg) ([file](../recordings/baseline/opus-high-5.cast), [log](../recordings/baseline/opus-high-5.session.jsonl)) |
| Opus 5.6 | xhigh | [18 s](svg/baseline/opus-xhigh-1.svg) ([file](../recordings/baseline/opus-xhigh-1.cast), [log](../recordings/baseline/opus-xhigh-1.session.jsonl)) · [19 s](svg/baseline/opus-xhigh-2.svg) ([file](../recordings/baseline/opus-xhigh-2.cast), [log](../recordings/baseline/opus-xhigh-2.session.jsonl)) · [17 s](svg/baseline/opus-xhigh-3.svg) ([file](../recordings/baseline/opus-xhigh-3.cast), [log](../recordings/baseline/opus-xhigh-3.session.jsonl)) · [18 s](svg/baseline/opus-xhigh-4.svg) ([file](../recordings/baseline/opus-xhigh-4.cast), [log](../recordings/baseline/opus-xhigh-4.session.jsonl)) · [20 s](svg/baseline/opus-xhigh-5.svg) ([file](../recordings/baseline/opus-xhigh-5.cast), [log](../recordings/baseline/opus-xhigh-5.session.jsonl)) |
| Opus 5.6 | max | [38 s](svg/baseline/opus-max-1.svg) ([file](../recordings/baseline/opus-max-1.cast), [log](../recordings/baseline/opus-max-1.session.jsonl)) · [45 s](svg/baseline/opus-max-2.svg) ([file](../recordings/baseline/opus-max-2.cast), [log](../recordings/baseline/opus-max-2.session.jsonl)) · [33 s](svg/baseline/opus-max-3.svg) ([file](../recordings/baseline/opus-max-3.cast), [log](../recordings/baseline/opus-max-3.session.jsonl)) · [42 s](svg/baseline/opus-max-4.svg) ([file](../recordings/baseline/opus-max-4.cast), [log](../recordings/baseline/opus-max-4.session.jsonl)) · [40 s](svg/baseline/opus-max-5.svg) ([file](../recordings/baseline/opus-max-5.cast), [log](../recordings/baseline/opus-max-5.session.jsonl)) |
| Sonnet 5.6 | low | [7 s](svg/baseline/sonnet-low-1.svg) ([file](../recordings/baseline/sonnet-low-1.cast), [log](../recordings/baseline/sonnet-low-1.session.jsonl)) · [6 s](svg/baseline/sonnet-low-2.svg) ([file](../recordings/baseline/sonnet-low-2.cast), [log](../recordings/baseline/sonnet-low-2.session.jsonl)) · [7 s](svg/baseline/sonnet-low-3.svg) ([file](../recordings/baseline/sonnet-low-3.cast), [log](../recordings/baseline/sonnet-low-3.session.jsonl)) · [8 s](svg/baseline/sonnet-low-4.svg) ([file](../recordings/baseline/sonnet-low-4.cast), [log](../recordings/baseline/sonnet-low-4.session.jsonl)) · [6 s](svg/baseline/sonnet-low-5.svg) ([file](../recordings/baseline/sonnet-low-5.cast), [log](../recordings/baseline/sonnet-low-5.session.jsonl)) |
| Sonnet 5.6 | medium | [7 s](svg/baseline/sonnet-medium-1.svg) ([file](../recordings/baseline/sonnet-medium-1.cast), [log](../recordings/baseline/sonnet-medium-1.session.jsonl)) · [8 s](svg/baseline/sonnet-medium-2.svg) ([file](../recordings/baseline/sonnet-medium-2.cast), [log](../recordings/baseline/sonnet-medium-2.session.jsonl)) · [9 s](svg/baseline/sonnet-medium-3.svg) ([file](../recordings/baseline/sonnet-medium-3.cast), [log](../recordings/baseline/sonnet-medium-3.session.jsonl)) · [6 s](svg/baseline/sonnet-medium-4.svg) ([file](../recordings/baseline/sonnet-medium-4.cast), [log](../recordings/baseline/sonnet-medium-4.session.jsonl)) · [7 s](svg/baseline/sonnet-medium-5.svg) ([file](../recordings/baseline/sonnet-medium-5.cast), [log](../recordings/baseline/sonnet-medium-5.session.jsonl)) |
| Sonnet 5.6 | high | [11 s](svg/baseline/sonnet-high-1.svg) ([file](../recordings/baseline/sonnet-high-1.cast), [log](../recordings/baseline/sonnet-high-1.session.jsonl)) · [11 s](svg/baseline/sonnet-high-2.svg) ([file](../recordings/baseline/sonnet-high-2.cast), [log](../recordings/baseline/sonnet-high-2.session.jsonl)) · [10 s](svg/baseline/sonnet-high-3.svg) ([file](../recordings/baseline/sonnet-high-3.cast), [log](../recordings/baseline/sonnet-high-3.session.jsonl)) · [10 s](svg/baseline/sonnet-high-4.svg) ([file](../recordings/baseline/sonnet-high-4.cast), [log](../recordings/baseline/sonnet-high-4.session.jsonl)) · [12 s](svg/baseline/sonnet-high-5.svg) ([file](../recordings/baseline/sonnet-high-5.cast), [log](../recordings/baseline/sonnet-high-5.session.jsonl)) |
| Sonnet 5.6 | xhigh | [12 s](svg/baseline/sonnet-xhigh-1.svg) ([file](../recordings/baseline/sonnet-xhigh-1.cast), [log](../recordings/baseline/sonnet-xhigh-1.session.jsonl)) · [11 s](svg/baseline/sonnet-xhigh-2.svg) ([file](../recordings/baseline/sonnet-xhigh-2.cast), [log](../recordings/baseline/sonnet-xhigh-2.session.jsonl)) · [13 s](svg/baseline/sonnet-xhigh-3.svg) ([file](../recordings/baseline/sonnet-xhigh-3.cast), [log](../recordings/baseline/sonnet-xhigh-3.session.jsonl)) · [13 s](svg/baseline/sonnet-xhigh-4.svg) ([file](../recordings/baseline/sonnet-xhigh-4.cast), [log](../recordings/baseline/sonnet-xhigh-4.session.jsonl)) · [13 s](svg/baseline/sonnet-xhigh-5.svg) ([file](../recordings/baseline/sonnet-xhigh-5.cast), [log](../recordings/baseline/sonnet-xhigh-5.session.jsonl)) |
| Sonnet 5.6 | max | [24 s](svg/baseline/sonnet-max-1.svg) ([file](../recordings/baseline/sonnet-max-1.cast), [log](../recordings/baseline/sonnet-max-1.session.jsonl)) · [24 s](svg/baseline/sonnet-max-2.svg) ([file](../recordings/baseline/sonnet-max-2.cast), [log](../recordings/baseline/sonnet-max-2.session.jsonl)) · [18 s](svg/baseline/sonnet-max-3.svg) ([file](../recordings/baseline/sonnet-max-3.cast), [log](../recordings/baseline/sonnet-max-3.session.jsonl)) · [24 s](svg/baseline/sonnet-max-4.svg) ([file](../recordings/baseline/sonnet-max-4.cast), [log](../recordings/baseline/sonnet-max-4.session.jsonl)) · [22 s](svg/baseline/sonnet-max-5.svg) ([file](../recordings/baseline/sonnet-max-5.cast), [log](../recordings/baseline/sonnet-max-5.session.jsonl)) |
| Haiku 5.5 | low | [33 s](svg/baseline/haiku-low-1.svg) ([file](../recordings/baseline/haiku-low-1.cast), [log](../recordings/baseline/haiku-low-1.session.jsonl)) · [26 s](svg/baseline/haiku-low-2.svg) ([file](../recordings/baseline/haiku-low-2.cast), [log](../recordings/baseline/haiku-low-2.session.jsonl)) · [25 s](svg/baseline/haiku-low-3.svg) ([file](../recordings/baseline/haiku-low-3.cast), [log](../recordings/baseline/haiku-low-3.session.jsonl)) · [27 s](svg/baseline/haiku-low-4.svg) ([file](../recordings/baseline/haiku-low-4.cast), [log](../recordings/baseline/haiku-low-4.session.jsonl)) · [16 s](svg/baseline/haiku-low-5.svg) ([file](../recordings/baseline/haiku-low-5.cast), [log](../recordings/baseline/haiku-low-5.session.jsonl)) |
| Haiku 5.5 | medium | [28 s](svg/baseline/haiku-medium-1.svg) ([file](../recordings/baseline/haiku-medium-1.cast), [log](../recordings/baseline/haiku-medium-1.session.jsonl)) · [32 s](svg/baseline/haiku-medium-2.svg) ([file](../recordings/baseline/haiku-medium-2.cast), [log](../recordings/baseline/haiku-medium-2.session.jsonl)) · [27 s](svg/baseline/haiku-medium-3.svg) ([file](../recordings/baseline/haiku-medium-3.cast), [log](../recordings/baseline/haiku-medium-3.session.jsonl)) · [26 s](svg/baseline/haiku-medium-4.svg) ([file](../recordings/baseline/haiku-medium-4.cast), [log](../recordings/baseline/haiku-medium-4.session.jsonl)) · [29 s](svg/baseline/haiku-medium-5.svg) ([file](../recordings/baseline/haiku-medium-5.cast), [log](../recordings/baseline/haiku-medium-5.session.jsonl)) |
| Haiku 5.5 | high | [30 s](svg/baseline/haiku-high-1.svg) ([file](../recordings/baseline/haiku-high-1.cast), [log](../recordings/baseline/haiku-high-1.session.jsonl)) · [39 s](svg/baseline/haiku-high-2.svg) ([file](../recordings/baseline/haiku-high-2.cast), [log](../recordings/baseline/haiku-high-2.session.jsonl)) · [41 s](svg/baseline/haiku-high-3.svg) ([file](../recordings/baseline/haiku-high-3.cast), [log](../recordings/baseline/haiku-high-3.session.jsonl)) · [23 s](svg/baseline/haiku-high-4.svg) ([file](../recordings/baseline/haiku-high-4.cast), [log](../recordings/baseline/haiku-high-4.session.jsonl)) · [34 s](svg/baseline/haiku-high-5.svg) ([file](../recordings/baseline/haiku-high-5.cast), [log](../recordings/baseline/haiku-high-5.session.jsonl)) |
| Haiku 5.5 | xhigh | [42 s](svg/baseline/haiku-xhigh-1.svg) ([file](../recordings/baseline/haiku-xhigh-1.cast), [log](../recordings/baseline/haiku-xhigh-1.session.jsonl)) · [40 s](svg/baseline/haiku-xhigh-2.svg) ([file](../recordings/baseline/haiku-xhigh-2.cast), [log](../recordings/baseline/haiku-xhigh-2.session.jsonl)) · [45 s](svg/baseline/haiku-xhigh-3.svg) ([file](../recordings/baseline/haiku-xhigh-3.cast), [log](../recordings/baseline/haiku-xhigh-3.session.jsonl)) · [39 s](svg/baseline/haiku-xhigh-4.svg) ([file](../recordings/baseline/haiku-xhigh-4.cast), [log](../recordings/baseline/haiku-xhigh-4.session.jsonl)) · [40 s](svg/baseline/haiku-xhigh-5.svg) ([file](../recordings/baseline/haiku-xhigh-5.cast), [log](../recordings/baseline/haiku-xhigh-5.session.jsonl)) |
| Haiku 5.5 | max | [77 s](svg/baseline/haiku-max-1.svg) ([file](../recordings/baseline/haiku-max-1.cast), [log](../recordings/baseline/haiku-max-1.session.jsonl)) · [56 s](svg/baseline/haiku-max-2.svg) ([file](../recordings/baseline/haiku-max-2.cast), [log](../recordings/baseline/haiku-max-2.session.jsonl)) · [59 s](svg/baseline/haiku-max-3.svg) ([file](../recordings/baseline/haiku-max-3.cast), [log](../recordings/baseline/haiku-max-3.session.jsonl)) · [78 s](svg/baseline/haiku-max-4.svg) ([file](../recordings/baseline/haiku-max-4.cast), [log](../recordings/baseline/haiku-max-4.session.jsonl)) · [69 s](svg/baseline/haiku-max-5.svg) ([file](../recordings/baseline/haiku-max-5.cast), [log](../recordings/baseline/haiku-max-5.session.jsonl)) |

## Play a recording in your own terminal

```
asciinema play recordings/ways/key-think-1.cast
```

Use a window of at least 110 × 34. `asciinema play -s 2 …` plays it twice as fast.
