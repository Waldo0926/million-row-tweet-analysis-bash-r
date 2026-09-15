# Data

The large course-distributed archive is intentionally **not included**.

The scripts expect a Sentiment140-style CSV or gzip-compressed CSV with six fields and no header:

1. sentiment / target (`0` negative, `4` positive)
2. tweet id
3. timestamp
4. query flag
5. user
6. tweet text

A widely available source is the Sentiment140 dataset (1.6 million tweets):

https://www.kaggle.com/datasets/kazanova/sentiment140

The original Stanford distribution has also historically been available from:

https://cs.stanford.edu/people/alecmgo/trainingandtestdata.zip

Place a compatible file in `data/raw/`, for example:

```text
data/raw/training.1600000.processed.noemoticon.csv.gz
```

Raw data is git-ignored to avoid accidentally committing a large dataset or redistributing a course-prepared copy.
