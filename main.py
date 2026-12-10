"""One Line From the Family Group Chat at 3 A.M. — make.fun entry.

The message is the classic 3 a.m. accident: a voice note meant for
one person, delivered to the whole family. Recognition lands first
— everyone has been in the chat where the wrong thing arrives at
the wrong hour — and then the turn: the apology asks the family to
ignore the voice note and, in the same breath, tells them exactly
which part to ignore. The damage is done by the correction, not
the mistake, and naming Saturday makes the spoiler unrecoverable.
That is the message nobody means to send at three in the morning:
not the secret, but the panicked attempt to unsend it in front of
everyone it was for.

Chosen from a 24-candidate tournament (funniness, instant
recognition, surprise), a top-eight pairwise bracket in criteria
order, and a final rewrite adding the party's day.

Validation is a pipeline. The candidate message flows through a
chain of small stages, each stage receiving the message and
returning either the message unchanged or a complaint string; the
first complaint stops the flow, the way a chat client would refuse
a message it cannot render. Stages, in flow order: the message
exists, it is unpadded, it is single-spaced, it fits on one
visible line, it hides no invisible format characters, it carries
no control characters, it fits the 180-character cap, it is exactly
one sentence, it contains a letter or digit, it opens as the
apology it is, and it encodes as clean UTF-8.

Output: entry.txt inside $MAKEFUN_OUTPUT_DIR (fallback /output).
Deterministic: no clock, no network, no randomness.
"""

import os
import sys
from functools import reduce

MESSAGE = (
    "Sorry, wrong chat — ignore that voice note, especially the "
    "part about Dad's surprise party on Saturday."
)
CAP = 180

HIDDEN = {
    "\u2028": "line separator",
    "\u2029": "paragraph separator",
    "\u200b": "zero-width space",
    "\u200c": "zero-width non-joiner",
    "\u200d": "zero-width joiner",
    "\u2060": "word joiner",
    "\u180e": "Mongolian vowel separator",
    "\ufeff": "byte-order mark",
    "\u00ad": "soft hyphen",
}


def stage_exists(text):
    return text if text.strip() else "message is empty"


def stage_padding(text):
    return text if text == text.strip() else "message is padded"


def stage_spacing(text):
    return text if "  " not in text else "message has a double space"


def stage_line(text):
    if "\n" in text or "\r" in text:
        return "message spans more than one line"
    return text


def stage_hidden(text):
    for ch in text:
        if ch in HIDDEN:
            return "message hides a " + HIDDEN[ch]
    return text


def stage_controls(text):
    for ch in text:
        if ch == "\t":
            continue
        code = ord(ch)
        if code < 0x20 or 0x7F <= code <= 0x9F:
            return "message holds control U+%04X" % code
    return text


def stage_length(text):
    if len(text) > CAP:
        return "message is %d chars, cap is %d" % (len(text), CAP)
    return text


def stage_sentence(text):
    marks = [ch for ch in text if ch in ".!?"]
    if len(marks) != 1:
        return "message has %d sentence enders" % len(marks)
    if text[-1] not in ".!?":
        return "message does not end on its ender"
    return text


def stage_content(text):
    if not any(ch.isalnum() for ch in text):
        return "message has no letter or digit"
    return text


def stage_apology(text):
    if not text.startswith("Sorry, wrong chat"):
        return "message must open as the wrong-chat apology"
    if "Saturday" not in text:
        return "message must name the party's day"
    return text


def stage_encoding(text):
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as err:
        return "message is not clean UTF-8: %s" % err
    return text


STAGES = [
    stage_exists,
    stage_padding,
    stage_spacing,
    stage_line,
    stage_hidden,
    stage_controls,
    stage_length,
    stage_sentence,
    stage_content,
    stage_apology,
    stage_encoding,
]


def flow(text):
    """Run the pipeline; complaints short-circuit the remaining stages."""

    def step(current, stage):
        if current != text:
            return current
        return stage(current)

    return reduce(step, STAGES, text)


def main():
    result = flow(MESSAGE)
    if result != MESSAGE:
        print("message rejected: " + result, file=sys.stderr)
        return 1
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(MESSAGE + "\n")
    print("wrote %s (%d chars)" % (path, len(MESSAGE)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
