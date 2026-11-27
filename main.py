#!/usr/bin/env python3
"""Write the one word to erase from the dictionary to /output/entry.txt.

Deterministic: no network, no clock, no randomness. The entry is a fixed
string. The program writes it to the path given as the first argument,
or $OUTPUT_PATH, or /output/entry.txt by default, and enforces the
competition gate: 1 to 77 characters, not only white space.
"""

import os
import sys
from pathlib import Path

TEXT = "whom"

MIN_LENGTH = 1
MAX_LENGTH = 77
FALLBACK_PATH = "/output/entry.txt"


class WordEntry:
    """One competition word, with the gate it has to pass and the write."""

    def __init__(self, text: str) -> None:
        self.text = text

    def char_count(self) -> int:
        return len(self.text)

    def word_count(self) -> int:
        return len(self.text.split())

    def validate(self) -> None:
        """Enforce the 1-77 character gate and the exactly-one-word rule.

        Raises ValueError if either fails.
        """
        count = self.char_count()
        if count < MIN_LENGTH or count > MAX_LENGTH:
            raise ValueError(f"entry is {count} characters, outside 1-77")
        if not self.text.strip():
            raise ValueError("entry is only white space")
        if self.word_count() != 1:
            raise ValueError("entry must be exactly one word")

    def store(self, path: Path) -> int:
        """Write the word exactly as it is, no trailing newline added.

        Returns the number of bytes written.
        """
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.text, encoding="utf-8")
        path.chmod(0o644)  # make.fun collects outputs as another user
        return len(self.text.encode("utf-8"))


def resolve_output_path(argv: list[str]) -> Path:
    """Pick the output path: argv[1], then $OUTPUT_PATH, then the default."""
    if len(argv) > 1:
        return Path(argv[1])
    env_path = os.environ.get("OUTPUT_PATH")
    if env_path:
        return Path(env_path)
    return Path(FALLBACK_PATH)


def run(argv: list[str]) -> int:
    entry = WordEntry(TEXT)
    try:
        entry.validate()
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 1
    target = resolve_output_path(argv)
    written = entry.store(target)
    print(f"wrote {written} bytes to {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv))
