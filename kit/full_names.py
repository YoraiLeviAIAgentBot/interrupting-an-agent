"""The last step for every picture and text: a model never stands without its version.   python3 full_names.py FILE ...      (changes the files in place)

Opus -> Opus 5.6, Sonnet -> Sonnet 5.6, Haiku -> Haiku 5.5. A name that already has its version stays as it is, and so does code in `backticks`.
"""
import re, sys

VERSION = {'Opus': '5.6', 'Sonnet': '5.6', 'Haiku': '5.5'}


def full(text):
    return re.sub(r'(`[^`\n]*`)|\b(Opus|Sonnet|Haiku)\b(?! 5\.\d)', lambda m: m[1] or '%s %s%s' % (m[2], VERSION[m[2]], ':' if re.match(r' \d', text[m.end():m.end() + 2]) else ''), text)      # a number right after the name needs a colon: Opus 5.6: 75 of 75


if __name__ == '__main__':
    for name in sys.argv[1:]:
        before = open(name, encoding='utf-8').read()
        after = full(before)
        if after != before:
            open(name, 'w', encoding='utf-8').write(after)
