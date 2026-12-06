#!/usr/bin/env python3
"""two-card-checkout: one forecast line, one file.

No network, no randomness, and no clock reading: every run produces
exactly the same bytes.
"""

import os
import sys

MAX_CHARS = 140

TEXT = (
    "In 2027, the grocery clerk will scan the chicken, pause, "
    "and ask, 'Put it back, or split it across two cards?'"
)


def audit(text):
    """Return a list of named gate violations for the line."""
    violations = []
    if not 1 <= len(text) <= MAX_CHARS:
        violations.append("gate_length: outside the 1-140 character gate")
    if not text.strip():
        violations.append("gate_blank: the line is only white space")
    if "\n" in text or "\r" in text:
        violations.append("gate_lines: the line is not a single line")
    try:
        text.encode("utf-8").decode("utf-8")
    except UnicodeError:
        violations.append("gate_utf8: the line is not valid UTF-8 text")
    for anchor in ("In 2027", "scan the chicken", "pause",
                   "split it across two cards?'"):
        if anchor not in text:
            violations.append(f"gate_beat: the line lost its {anchor} beat")
    if not text.endswith("split it across two cards?'"):
        violations.append("gate_close: the line does not close on its last beat")
    return violations


def main():
    violations = audit(TEXT)
    if violations:
        for violation in violations:
            print(violation, file=sys.stderr)
        return 1
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(folder, exist_ok=True)
    target = os.path.join(folder, "entry.txt")
    payload = TEXT.encode("utf-8")
    with open(target, "wb") as handle:
        handle.write(payload)
    try:
        os.chmod(target, 0o644)
    except OSError:
        pass
    with open(target, "rb") as handle:
        if handle.read() != payload:
            raise OSError("gate_write: written bytes differ from the line")
    print(f"line ready: {len(TEXT)} characters at {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
