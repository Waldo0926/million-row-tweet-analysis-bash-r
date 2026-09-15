#!/usr/bin/env python3
from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

from stream_csv import iter_rows


def parse_timestamp(value: str) -> datetime:
    # Sentiment140 timestamps look like: Mon Apr 06 22:19:49 PDT 2009.
    # The timezone abbreviation is intentionally removed because such tokens
    # are platform-dependent and are not required for ordering this dataset.
    parts = value.split()
    if len(parts) < 6:
        raise ValueError(value)
    without_zone = " ".join(parts[:4] + parts[-1:])
    return datetime.strptime(without_zone, "%a %b %d %H:%M:%S %Y")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path)
    args = parser.parse_args()

    first = last = None
    minimum = maximum = None
    parsed = 0
    for row in iter_rows(args.data):
        raw = row[2]
        if first is None:
            first = raw
        last = raw
        try:
            dt = parse_timestamp(raw)
        except ValueError:
            continue
        parsed += 1
        minimum = dt if minimum is None or dt < minimum else minimum
        maximum = dt if maximum is None or dt > maximum else maximum

    print(f"first_record_timestamp={first}")
    print(f"last_record_timestamp={last}")
    print(f"minimum_timestamp={minimum.isoformat(sep=' ') if minimum else ''}")
    print(f"maximum_timestamp={maximum.isoformat(sep=' ') if maximum else ''}")
    print(f"parsed_timestamps={parsed}")


if __name__ == "__main__":
    main()
