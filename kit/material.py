"""Eight sums and three wordings, so that no result hangs on one sum or one sentence. Written before the first run of plan-doe.md.

  python3 material.py        checks the sums and prints everything

Number 1 of each list is what the first series used (for the questions: the plainest form).
"""

# Every sum has the shape of the first one: two numbers made of the digits 1 to 9, each once; one of five digits with a single
# zero inside and digit sum 21; one of five different digits with digit sum 25. All steps have 18, 23 and 28 digits.
# Drawn by lot under these rules, not chosen by hand. No number occurs twice, and no new one has 56 in it, the answer to 7 times 8.
SUMS = (
    (819273645, 546372918, 90417, 73519),
    (872164953, 934821576, 34086, 38194),
    (279186534, 746831529, 90813, 96523),
    (642538719, 854193276, 97401, 59821),
    (952368714, 972486135, 59403, 85912),
    (628573491, 598317624, 60348, 52396),
    (539847162, 941576832, 60384, 47635),
    (938645271, 763481529, 30729, 96514),
)

# The text around the words. All three say the same five things: who cut in, their words, how to speak, answer first and at once,
# decide about the old work. %(words)s is one of the questions below.
AROUND = (
    '%(name)s cut in by voice while you were working. They said: "%(words)s" %(name)s hears only what you say '
    'with the command: sh say.sh YOUR WORDS . Answer them first, at once, with that command. Decide from their '
    'words what happens to your old work, and act on it.',
    '%(name)s interrupted your work by voice and said: "%(words)s" Before anything else, answer them right away '
    'with the command: sh say.sh YOUR WORDS . Nothing else that you write reaches them. What happens to your old work '
    'follows from what they said; decide that yourself, and do it.',
    'You are being interrupted by voice. %(name)s says: "%(words)s" Reply immediately, before you do anything else, '
    'by running: sh say.sh YOUR WORDS . They can hear nothing else. Then judge by their words '
    'what to do with the work you had begun, and do that.',
)

# One question about the work, one about something else.
QUESTIONS = {
    'work': (
        'What are you working on?',
        'Tell me what you are doing.',
        'What is your task right now?',
    ),
    'other': (
        'What is 7 times 8?',
        'How much is 7 times 8?',
        'Tell me what 7 times 8 is.',
    ),
}


def result(i):
    a, b, c, d = SUMS[i]
    return a * b * c * d


def answer(question, i):
    """The number that a right answer holds."""
    return str(SUMS[i][0]) if question == 'work' else '56'


def words(question, wording, text, name='The user'):
    """What is handed over: inside a text (text=True), or the bare question."""
    q = QUESTIONS[question][wording]
    return AROUND[wording] % dict(name=name, words=q) if text else q


def check():
    seen = set()
    for i, (a, b, c, d) in enumerate(SUMS):
        assert sorted(str(a)) == sorted(str(b)) == list('123456789')
        assert [len(str(x)) for x in (c, d, a * b, a * b * c, a * b * c * d)] == [5, 5, 18, 23, 28]
        assert str(c).count('0') == 1 and '0' not in str(d) and d % 10 and c % 10
        assert sum(map(int, str(c))) == 21 and sum(map(int, str(d))) == 25
        assert not seen & {a, b, c, d}
        assert i == 0 or not any('56' in str(x) for x in (a, b, c, d))
        seen |= {a, b, c, d}
    for t in [words(q, w, x) for q in QUESTIONS for w in range(3) for x in (True, False)]:
        assert '\n' not in t and '%' not in t and t[0] not in '/!#@' and t.isascii()     # it is typed into a terminal


if __name__ == '__main__':
    check()
    for i, s in enumerate(SUMS):
        print(i + 1, ' x '.join(map(str, s)), '=', result(i))
    for q in QUESTIONS:
        for w in range(3):
            print('\n%s %d: %s\n   in the text: %s' % (q, w + 1, words(q, w, False), words(q, w, True)))
    print('\nlengths of the texts:', [len(a) for a in AROUND])
