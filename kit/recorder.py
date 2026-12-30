"""Reads the raw output of a tmux pane on stdin and writes an asciicast v2 file, playable with `asciinema play FILE`."""
import codecs, json, os, re, sys, time

out, cols, rows = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
start, decode = time.time(), codecs.getincrementaldecoder('utf-8')('replace').decode
# the start screen names the subscription; that is nobody's business
no_plan = lambda s: re.sub(r'· Claude (Ultra|Max|Pro|Team|Enterprise)\b', lambda m: ' ' * len(m[0]), s)
with open(out, 'w', buffering=1) as f:
    f.write(json.dumps({'version': 2, 'width': cols, 'height': rows, 'timestamp': int(start), 'x_start': start}) + '\n')
    if os.path.exists(out + '.first'):              # the screen as it stood when the recording began
        with open(out + '.first', newline='') as first:
            f.write(json.dumps([0, 'o', no_plan(first.read())]) + '\n')
        os.remove(out + '.first')
    while True:
        data = os.read(0, 65536)
        if not data:
            break
        f.write(json.dumps([round(time.time() - start, 4), 'o', no_plan(decode(data))]) + '\n')
