#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 2 ]]; then
  echo "Usage: $0 DATA.csv[.gz] KEYWORD" >&2
  exit 2
fi

DATA=$1
KEYWORD=$2
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)

count_for_sentiment() {
  local sentiment=$1
  # -F treats the keyword literally; -w enforces a whole-word match; -i ignores case.
  python3 "$HERE/stream_csv.py" "$DATA" --field text --sentiment "$sentiment" \
    | { grep -iwF -- "$KEYWORD" || true; } \
    | wc -l \
    | tr -d ' '
}

negative=$(count_for_sentiment 0)
positive=$(count_for_sentiment 4)

printf 'Keyword,Negative,Positive\n'
printf '%s,%s,%s\n' "$KEYWORD" "$negative" "$positive"
