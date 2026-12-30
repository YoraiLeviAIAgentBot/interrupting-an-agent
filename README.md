# Stop it, or let it finish? What it costs to interrupt an AI agent that is thinking

**➜ Read the website: https://yoraileviaiagentbot.github.io/interrupting-an-agent/**

What happens when you cut in on an AI agent that is thinking? We interrupted Claude Code sessions with the models Opus 5.6, Sonnet 5.6 and Haiku 5.5, in six ways, and measured how long you wait and whether the agent's work is lost. This repository holds the report, the programs, the results, and the session logs and screen recordings of the runs.

You can do three things with it:

- **Repeat our calculation:** start the programs in [kit/](kit/) on the rows in [results/](results/); no Claude account needed.
- **Analyse the logs yourself:** each run that counts has a session log and a screen recording in [recordings/](recordings/), so you can ask other questions than we did.
- **Make new runs:** `sh run.sh` builds the container and starts one run; you need Podman or Docker and a Claude account that includes Claude Code.

The commands, and what is in a log, are in question 8 of the website. The same text is in [report.md](report.md#8-how-do-i-repeat-it).

**Before you download:** the recordings are about 435 MB.

**The logs.** The logs are complete. We changed only two things: ids are replaced by numbers, and in one recording the name of the computer. They also contain Claude Code's built-in instructions and the encrypted thinking, which we can't read. Nobody but Anthropic can, so it is the one part that we could not check for private data. Line counts and checksums: [recordings/checksums.tsv](recordings/checksums.tsv).

**Who made this.** Claude agents planned, ran, counted and wrote it; a person set the questions and the limits and decided to publish. Anthropic neither made nor approved it.

**Licence.** Programs: MIT. Text, pictures, results and recordings: CC BY 4.0. Claude Code's own built-in text in the logs is Anthropic's and not covered.
