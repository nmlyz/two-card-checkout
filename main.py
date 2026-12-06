#!/usr/bin/env python3
"""Print nothing fancy: drop one 2027 forecast into entry.txt.

The wording never changes between runs, and nothing here reaches
out to a network or reads a clock.
"""

from os import chmod, environ, makedirs, path
from sys import exit as leave, stderr

# The gate allows at most 140 characters on the filed line.
LIMIT = 140
FORECAST = (
    "In 2027, the grocery clerk will scan the chicken, pause, "
    "and ask, 'Put it back, or split it across two cards?'"
)
BEATS = ("In 2027", "scan the chicken", "pause", "two cards?'")
CLOSING = "split it across two cards?'"


def problems(text):
    """Name every way the forecast could break its 140-character gate."""
    found = []
    if len(text) < 1 or len(text) > LIMIT:
        found.append("gate_length: forecast falls outside 1-140 characters")
    if text.strip() == "":
        found.append("gate_blank: forecast holds nothing but spaces")
    if "\n" in text or "\r" in text:
        found.append("gate_lines: forecast spills past a single line")
    try:
        text.encode("utf-8").decode("utf-8")
    except UnicodeError:
        found.append("gate_utf8: forecast is not clean UTF-8")
    for beat in BEATS:
        if beat not in text:
            found.append("gate_beat: forecast dropped its " + beat + " moment")
    if not text.endswith(CLOSING):
        found.append("gate_close: forecast ends before its final question")
    return found


def main():
    complaints = problems(FORECAST)
    for complaint in complaints:
        print(complaint, file=stderr)
    if complaints:
        return 1
    destination_dir = environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    makedirs(destination_dir, exist_ok=True)
    destination = path.join(destination_dir, "entry.txt")
    data = FORECAST.encode("utf-8")
    with open(destination, "wb") as stream:
        stream.write(data)
    try:
        chmod(destination, 0o644)
    except OSError:
        pass
    with open(destination, "rb") as stream:
        if stream.read() != data:
            raise OSError("gate_write: bytes on disk differ from the forecast")
    print("forecast filed:", len(FORECAST), "characters ->", destination)
    return 0


leave(main())
