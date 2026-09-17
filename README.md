# Million-Row Tweet Analysis with Bash & R

[![Type](https://img.shields.io/badge/Type-Data_Analysis-2563eb?style=for-the-badge)](#)
[![Tech](https://img.shields.io/badge/Tech-Bash_%C2%B7_Python_%C2%B7_R-7c3aed?style=for-the-badge)](#)
[![License](https://img.shields.io/badge/License-MIT-16a34a?style=for-the-badge)](LICENSE)


**English** · [中文](README.zh-CN.md)

A streaming data-analysis project for a **1.47 million-row Sentiment140-style tweet dataset**, combining Unix/Bash pipelines, a CSV-safe Python streaming boundary, and base R for time-series aggregation and visualisation.

> **Project context:** this is a **2026 portfolio refactor** of data-processing work completed during Monash University FIT1043 *Introduction to Data Science*. It is not the original assessment submission and does not include assignment specifications, marking rubrics, course solutions, screenshots, student-identifying information, or the original course-distributed archive.

## What this project demonstrates

- processing a large gzip-compressed dataset without fully extracting it;
- Unix pipeline tools: `grep`, `sort`, `uniq`, `wc`, `tr`, `awk`, redirection, and command substitution;
- CSV-safe streaming of quoted tweet text that may itself contain commas;
- sentiment-conditioned keyword analysis;
- tokenisation and stop-word filtering with shell pipelines;
- timestamp extraction and robust date-range checks;
- base R parsing, daily aggregation, CSV export, and visualisation;
- automated tests for edge cases such as commas inside quoted tweet text and social-media handles.

## Why the refactor uses a small Python parser

The original exploratory workflow used commands such as:

```bash
awk -F',' '{print $6}'
```

That is fast for classroom exploration, but it is **not a correct general CSV parser**: tweet text can be quoted and contain commas. A comma inside the tweet causes a naive field split to truncate or misread the text.

The portfolio version therefore keeps the shell-pipeline approach while using Python's standard-library `csv` module only at the CSV boundary:

```bash
python3 scripts/stream_csv.py data.csv.gz --field text --sentiment 0 \
  | grep -iwF -- "coffee" \
  | wc -l
```

This small change makes the analysis materially more reliable without loading the whole dataset into memory.

## Dataset profile

Reference results from the original course-prepared archive:

| Metric | Result |
| --- | ---: |
| Records | **1,471,793** |
| Unique users | **626,684** |
| First record timestamp | 2009-04-06 22:19:49 |
| Last record timestamp | 2009-06-16 08:40:50 |
| Global minimum timestamp | **2009-04-06 22:19:49** |
| Global maximum timestamp | **2009-06-25 10:28:31** |

The difference between the last record and the global maximum is important: the file is **not globally sorted by timestamp**, so reading only the first and last rows is not sufficient for a true date-range calculation.

## Sentiment-conditioned keyword analysis

Using whole-word, case-insensitive matching on correctly parsed tweet text:

| Keyword | Negative | Positive |
| --- | ---: | ---: |
| `coffee` | 2,311 | 3,662 |
| `work` | 40,102 | 17,288 |

These are lexical co-occurrence counts, not causal or semantic conclusions. A tweet containing `work` can still be sarcastic, negated, quoted, or contextually unrelated to the user's own attitude.

## Country-mention time series

The pipeline extracts whole-word `Australia` mentions from the text field while excluding handles such as `@australia123`. In the reference archive, the CSV-safe refactor found **1,286** matching tweets. The largest daily count was **97 tweets on 2009-06-06**.

![Australia daily activity](results/australia_daily_activity_reference.png)

The checked-in image is a reference preview from the aggregated CSV. The actual project workflow uses [`r/daily_activity.R`](r/daily_activity.R) to parse timestamps, aggregate by day, write a CSV, and generate the plot with base R.

## Architecture

```mermaid
flowchart LR
    A[CSV / CSV.GZ] --> B[Python csv streaming boundary]
    B --> C1[Bash: grep / sort / uniq / wc]
    B --> C2[Timestamp mention extraction]
    C1 --> D1[Keyword sentiment CSV]
    C1 --> D2[Top-word counts]
    C2 --> E[R: POSIXct parsing]
    E --> F[Daily aggregation]
    F --> G[CSV + PNG]
```

## Repository structure

```text
million-row-tweet-analysis-bash-r/
├── .github/workflows/ci.yml
├── config/
│   └── stopwords.txt
├── data/
│   ├── README.md
│   └── raw/                      # git-ignored
├── r/
│   └── daily_activity.R
├── results/
│   ├── reference_summary.csv
│   ├── keyword_sentiment.csv
│   ├── australia_daily_counts.csv
│   └── australia_daily_activity_reference.png
├── scripts/
│   ├── stream_csv.py
│   ├── date_range.py
│   ├── extract_mentions.py
│   ├── profile_dataset.sh
│   ├── keyword_sentiment.sh
│   ├── top_words.sh
│   ├── extract_country_timestamps.sh
│   └── run_all.sh
└── tests/
    ├── fixtures/
    └── test_streaming.py
```

## Data

The scripts expect a Sentiment140-style six-column CSV with no header:

1. sentiment / target (`0` negative, `4` positive)
2. tweet id
3. timestamp
4. query flag
5. user
6. tweet text

The public Sentiment140 dataset contains 1.6 million tweets and follows this schema:

https://www.kaggle.com/datasets/kazanova/sentiment140

The exact course-prepared 1.47M-row archive is not redistributed. See [`data/README.md`](data/README.md).

## Requirements

For the shell/Python stages:

- Python 3.10+
- Bash
- `grep`, `sort`, `uniq`, `wc`, `tr`, `awk`
- `gzip`

For the final daily aggregation/plot:

- R / `Rscript`

The R script uses only base R; no external R packages are required.

## Quick start

### 1. Put the dataset in `data/raw/`

For example:

```text
data/raw/training.1600000.processed.noemoticon.csv.gz
```

### 2. Profile the dataset

```bash
bash scripts/profile_dataset.sh \
  data/raw/training.1600000.processed.noemoticon.csv.gz
```

### 3. Compare a keyword across sentiment labels

```bash
bash scripts/keyword_sentiment.sh \
  data/raw/training.1600000.processed.noemoticon.csv.gz \
  coffee
```

Example output:

```text
Keyword,Negative,Positive
coffee,2311,3662
```

### 4. Inspect top words

```bash
bash scripts/top_words.sh \
  data/raw/training.1600000.processed.noemoticon.csv.gz \
  0 \
  10
```

Use sentiment `4` for positive tweets.

### 5. Extract country mentions and plot daily activity

```bash
bash scripts/extract_country_timestamps.sh \
  data/raw/training.1600000.processed.noemoticon.csv.gz \
  australia \
  results/australia_timestamps.txt

Rscript r/daily_activity.R \
  results/australia_timestamps.txt \
  results/australia_daily_counts.csv \
  results/australia_daily_activity.png
```

### 6. Run everything

```bash
bash scripts/run_all.sh \
  data/raw/training.1600000.processed.noemoticon.csv.gz \
  results/generated
```

### 7. Run tests

```bash
python -m unittest discover -s tests -v
```

The included synthetic fixture intentionally contains commas inside quoted tweet text and an `@australia123` handle so those failure modes are tested without distributing real course data.

## Engineering notes

### Streaming instead of full extraction

The workflow operates on `.gz` input directly. This keeps disk usage small and lets commands consume rows incrementally rather than materialising a large intermediate CSV.

### CSV correctness

Shell field splitting is deliberately separated from CSV parsing. `scripts/stream_csv.py` uses `csv.reader`, then sends only the requested field into the rest of the Unix pipeline.

### Date ordering

`date_range.py` scans all timestamps and computes the true minimum/maximum. It removes timezone abbreviations such as `PDT` before parsing because platform support for abbreviations is inconsistent.

### Country mentions are not geolocation

`Australia` analysis means **tweets whose text contains the word Australia**. It does not imply that the tweet was posted from Australia. The dataset does not provide a reliable geographic field for that conclusion.

## Limitations

- Sentiment140 labels are distant-supervision labels, so they are noisy rather than human-verified sentiment for every tweet.
- Whole-word keyword counts do not understand negation, sarcasm, or context.
- The stop-word pipeline is intentionally lightweight and does not perform stemming or lemmatisation.
- The course-prepared archive is a subset/variant of the public Sentiment140-style data, so counts from another distribution may differ.

## Academic-integrity note

This is a post-course portfolio refactor. It intentionally excludes Monash teaching material, assignment prompts, rubrics, official solutions, screenshots, and the original submission document. The public repository demonstrates the underlying data-engineering techniques rather than publishing a coursework answer set.

## License

Code in this repository is released under the [MIT License](LICENSE). Dataset licensing and redistribution terms remain with the original dataset provider.
