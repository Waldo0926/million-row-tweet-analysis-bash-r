#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
from pathlib import Path

from stream_csv import iter_rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract timestamps for whole-word mentions in tweet text.")
    parser.add_argument("data", type=Path)
    parser.add_argument("term")
    parser.add_argument("--include-handles", action="store_true")
    args = parser.parse_args()

    escaped = re.escape(args.term)
    mention = re.compile(rf"(?i)(?<!\w){escaped}(?!\w)")
    handle = re.compile(rf"(?i)@[A-Za-z0-9_]*{escaped}[A-Za-z0-9_]*")

    for row in iter_rows(args.data):
        text = row[5]
        if not mention.search(text):
            continue
        if not args.include_handles and handle.search(text):
            continue
        print(row[2])


if __name__ == "__main__":
    main()
