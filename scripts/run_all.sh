#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 1 || $# -gt 2 ]]; then
  echo "Usage: $0 DATA.csv[.gz] [OUTPUT_DIR]" >&2
  exit 2
fi

DATA=$1
OUT=${2:-results/generated}
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
mkdir -p "$OUT"

"$HERE/profile_dataset.sh" "$DATA" | tee "$OUT/profile.txt"

{
  echo 'Keyword,Negative,Positive'
  for keyword in coffee work; do
    "$HERE/keyword_sentiment.sh" "$DATA" "$keyword" | tail -n 1
  done
} > "$OUT/keyword_sentiment.csv"

"$HERE/top_words.sh" "$DATA" 0 10 > "$OUT/top_words_negative.txt"
"$HERE/top_words.sh" "$DATA" 4 10 > "$OUT/top_words_positive.txt"
"$HERE/extract_country_timestamps.sh" "$DATA" australia "$OUT/australia_timestamps.txt"

if command -v Rscript >/dev/null 2>&1; then
  Rscript "$HERE/../r/daily_activity.R" \
    "$OUT/australia_timestamps.txt" \
    "$OUT/australia_daily_counts.csv" \
    "$OUT/australia_daily_activity.png"
else
  echo 'Rscript not found; skipping R aggregation/plot.' >&2
fi
