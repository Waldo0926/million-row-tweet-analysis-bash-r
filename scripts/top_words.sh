#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 2 || $# -gt 3 ]]; then
  echo "Usage: $0 DATA.csv[.gz] SENTIMENT(0|4) [TOP_N]" >&2
  exit 2
fi

DATA=$1
SENTIMENT=$2
TOP_N=${3:-10}
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
STOPWORDS="$HERE/../config/stopwords.txt"

python3 "$HERE/stream_csv.py" "$DATA" --field text --sentiment "$SENTIMENT" \
  | tr '[:upper:]' '[:lower:]' \
  | tr -cs '[:alpha:]' '\n' \
  | { grep -vwF -f "$STOPWORDS" || true; } \
  | { grep -Ev '^(amp|quot|lt|gt|com)$' || true; } \
  | awk 'length($0) >= 3' \
  | LC_ALL=C sort \
  | uniq -c \
  | sort -nr \
  | awk -v n="$TOP_N" 'NR <= n'
