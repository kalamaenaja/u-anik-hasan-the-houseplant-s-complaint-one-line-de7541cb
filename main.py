#!/usr/bin/env python3
"""The Houseplant's Complaint, One Line.

Writes one text message — a single line from a thirsty houseplant to its
owner after a week without water — to /output/entry.txt.

Entry for make.fun bounty "The Houseplant's Complaint, One Line"
(u-anik-hasan-the-houseplant-s-complaint-one-line-de7541cb).
"""

import os

LINE = "You charged your phone every night this week. I got sunlight, dust, and betrayal."


def main() -> None:
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(LINE + "\n")
    print(LINE)


if __name__ == "__main__":
    main()
