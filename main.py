#!/usr/bin/env python3
"""One-line entry writer, organised as a tiny guarded pipeline.

Rationale for this shape: the program has exactly one job — put one
fixed sentence into a file — so the code is split into three explicit
stages instead of one flat procedure. A source stage owns the sentence,
a guard stage checks the sentence before anything touches the disk,
and a sink stage resolves the destination and writes. Keeping the
stages separate means a later change to the sentence, the checks, or
the destination touches one place only. The guard runs twice: once on
the sentence in memory and once by reading the file back after the
write, so a truncated or altered write is caught instead of silently
shipped. The destination follows a simple precedence — an explicit
command-line argument wins, then the OUTPUT_DIR environment variable,
then the conventional /output directory — so the same program works
both inside the harness and when run by hand.
"""

import os
import sys
from pathlib import Path

SENTENCE = "You charged your phone every night this week. I got sunlight, dust, and betrayal."

REQUIRED_WORDS = ("phone", "sunlight", "dust", "betrayal")


class SentenceSource:
    """Owns the single sentence and exposes it read-only."""

    def __init__(self, text: str) -> None:
        self._text = text

    @property
    def text(self) -> str:
        return self._text


class SentenceGuard:
    """Checks a sentence is a single, complete, expected line."""

    def __init__(self, required_words) -> None:
        self._required_words = required_words

    def check(self, text: str) -> None:
        if not text:
            raise ValueError("sentence is empty")
        if "\n" in text or "\r" in text:
            raise ValueError("sentence must be a single line")
        if not text.endswith("."):
            raise ValueError("sentence must end with a full stop")
        for word in self._required_words:
            if word not in text:
                raise ValueError(f"sentence is missing required word: {word}")


class EntrySink:
    """Resolves the destination directory and writes the entry file."""

    def __init__(self, argv, environ) -> None:
        self._argv = argv
        self._environ = environ

    def resolve_directory(self) -> Path:
        if len(self._argv) > 1 and self._argv[1]:
            return Path(self._argv[1])
        return Path(self._environ.get("OUTPUT_DIR", "/output"))

    def write(self, text: str) -> Path:
        directory = self.resolve_directory()
        directory.mkdir(parents=True, exist_ok=True)
        target = directory / "entry.txt"
        target.write_text(text + "\n", encoding="utf-8")
        return target


def publish() -> Path:
    source = SentenceSource(SENTENCE)
    guard = SentenceGuard(REQUIRED_WORDS)
    guard.check(source.text)
    sink = EntrySink(sys.argv, os.environ)
    written = sink.write(source.text)
    roundtrip = written.read_text(encoding="utf-8").rstrip("\n")
    guard.check(roundtrip)
    if roundtrip != source.text:
        raise ValueError("written entry does not match the sentence")
    print(source.text)
    return written


if __name__ == "__main__":
    publish()
