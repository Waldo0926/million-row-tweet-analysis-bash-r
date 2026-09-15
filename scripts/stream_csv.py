#!/usr/bin/env python3
"""Safely stream fields from Sentiment140-style CSV/CSV.GZ files.

The original coursework used awk -F',' for quick exploration. That is not a
CSV-safe parser when tweet text contains commas. This helper keeps the Unix
pipeline workflow while using Python's standard csv module at the parsing
boundary.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import sys
from pathlib import Path
from typing import TextIO

FIELD_INDEX = {
    "sentiment": 0,
    "id": 1,
    "date": 2,
    "query": 3,
    "user": 4,
    "text": 5,
}


def open_text(path: Path, encoding: str) -> TextIO:
    if path.suffix.lower() == ".gz":
        return gzip.open(path, "rt", encoding=encoding, newline="", errors="replace")
    return path.open("r", encoding=encoding, newline="", errors="replace")


def iter_rows(path: Path, encoding: str = "latin-1"):
    with open_text(path, encoding) as handle:
        reader = csv.reader(handle)
        for row in reader:
            if len(row) < 6:
                continue
            yield row


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path)
    parser.add_argument("--field", choices=FIELD_INDEX, required=True)
    parser.add_argument("--sentiment", choices=["0", "4"], default=None)
    parser.add_argument("--encoding", default="latin-1")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    idx = FIELD_INDEX[args.field]
    for row in iter_rows(args.data, args.encoding):
        if args.sentiment is not None and row[0] != args.sentiment:
            continue
        value = row[idx].replace("\r", " ").replace("\n", " ")
        print(value)


if __name__ == "__main__":
    main()
