#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 3 ]]; then
  echo "Usage: $0 DATA.csv[.gz] COUNTRY OUTPUT.txt" >&2
  exit 2
fi

DATA=$1
COUNTRY=$2
OUTPUT=$3
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)

python3 "$HERE/extract_mentions.py" "$DATA" "$COUNTRY" > "$OUTPUT"
printf 'wrote=%s\n' "$OUTPUT"
printf 'rows=%s\n' "$(wc -l < "$OUTPUT" | tr -d ' ')"
