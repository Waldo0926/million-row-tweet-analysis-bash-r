#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 ]]; then
  echo "Usage: $0 DATA.csv[.gz]" >&2
  exit 2
fi

DATA=$1
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)

rows=$(python3 "$HERE/stream_csv.py" "$DATA" --field id | wc -l | tr -d ' ')
unique_users=$(python3 "$HERE/stream_csv.py" "$DATA" --field user | LC_ALL=C sort -u | wc -l | tr -d ' ')

printf 'rows=%s\n' "$rows"
printf 'unique_users=%s\n' "$unique_users"
python3 "$HERE/date_range.py" "$DATA"
