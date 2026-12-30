# The line above the mode, in every test session: model, thinking level, date, version.
# Claude Code hands these facts over itself, as JSON on stdin.
python3 -c '
import sys
import json, time
d = json.load(sys.stdin)
gap = "\n" if len(sys.argv) > 1 and int(sys.argv[1]) < 90 else " · "      # two lines in a narrow window
print("%s · thinking level %s%s%s · Claude Code %s" % (d["model"]["display_name"], d.get("effort", {}).get("level", "not set"), gap, time.strftime("%d %b %Y, %H:%M"), d["version"]))' "$@"
