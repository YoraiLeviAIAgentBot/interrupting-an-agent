# The recordings

These are the complete raw files of the runs. Nothing is left out: 1,268 session logs and 1,278 screen recordings, about 430 MB. The largest file has 1.1 MB.

One run gives two files with the same name:

- `NAME.cast`: what stood on the screen. Play it with `python3 kit/play.py FILE.cast`.
- `NAME.session.jsonl`: the log that Claude Code wrote, one record on each line. It also holds the instructions and tool descriptions that Claude Code gave to the model.

Nine recordings of attempts have no log. `side-by-side/side-by-side.cast` has none either, because it is put together from three runs.

## What we replaced

Only two things, with [kit/publish_clean.py](../kit/publish_clean.py). Everything else is the same, byte for byte.

- **Ids.** The ids of sessions, messages, requests, tool calls, log lines and background commands are now numbers of the same length, for example `00000000-0000-0000-0000-000000000002`. The same id always has the same number, in all folders and in `results/`.
- **The name of a computer.** It stood nine times in `side-by-side/side-by-side.cast` and now reads `the-test-computer`.

## What you can't read

The field `signature` holds the model's encrypted thinking. We left it as it is. We can't read it, so we can't check what is in it either. The field `thinking` beside it is always empty.

## checksums.tsv

One line for each file: its path, the number of lines, the sha256 of the original, and the sha256 of the file here. With the last one you can check your download. We keep the originals; the third column shows later that a file belongs to its original.

For the file with the computer's name, `-` stands in place of the original's sum. Otherwise somebody could try names until the sum fits.
