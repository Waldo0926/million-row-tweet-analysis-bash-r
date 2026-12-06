import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
FIXTURE = ROOT / "tests" / "fixtures" / "sample_sentiment140.csv.gz"
sys.path.insert(0, str(SCRIPTS))

from stream_csv import iter_rows  # noqa: E402


class StreamingTests(unittest.TestCase):
    def test_csv_parser_preserves_commas_inside_tweet_text(self):
        rows = list(iter_rows(FIXTURE))
        self.assertEqual(len(rows), 10)
        self.assertEqual(rows[0][5], "coffee is bad, work is worse")
        self.assertEqual(rows[-1][5], "commas, inside, tweet text")

    def test_keyword_sentiment_counts(self):
        proc = subprocess.run(
            ["bash", str(SCRIPTS / "keyword_sentiment.sh"), str(FIXTURE), "coffee"],
            check=True,
            capture_output=True,
            text=True,
        )
        lines = proc.stdout.strip().splitlines()
        self.assertEqual(lines[-1], "coffee,1,2")

    def test_country_extraction_excludes_handles(self):
        proc = subprocess.run(
            [sys.executable, str(SCRIPTS / "extract_mentions.py"), str(FIXTURE), "australia"],
            check=True,
            capture_output=True,
            text=True,
        )
        timestamps = [line for line in proc.stdout.splitlines() if line]
        self.assertEqual(len(timestamps), 2)
        self.assertTrue(all("Apr" in ts for ts in timestamps))

    def test_date_range(self):
        proc = subprocess.run(
            [sys.executable, str(SCRIPTS / "date_range.py"), str(FIXTURE)],
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("minimum_timestamp=2009-04-06 22:19:49", proc.stdout)
        self.assertIn("maximum_timestamp=2009-04-15 18:00:00", proc.stdout)

    def test_keyword_sentiment_zero_matches(self):
        proc = subprocess.run(
            ["bash", str(SCRIPTS / "keyword_sentiment.sh"), str(FIXTURE), "nonexistentkeyword"],
            check=True,
            capture_output=True,
            text=True,
        )
        lines = proc.stdout.strip().splitlines()
        self.assertEqual(lines[-1], "nonexistentkeyword,0,0")

    def test_top_words_truncates_without_sigpipe(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            sample = Path(tmpdir) / "many_words.csv"
            rows = [
                f'"4","{i}","Mon Apr 06 22:19:49 PDT 2009","NO_QUERY","user{i}","alpha{i} beta{i} gamma{i}"\n'
                for i in range(500)
            ]
            sample.write_text("".join(rows), encoding="utf-8")
            proc = subprocess.run(
                ["bash", str(SCRIPTS / "top_words.sh"), str(sample), "4", "3"],
                check=True,
                capture_output=True,
                text=True,
            )
            lines = [line for line in proc.stdout.splitlines() if line.strip()]
            self.assertEqual(len(lines), 3)

    def test_extract_mentions_keeps_tweet_with_handle_and_real_mention(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            sample = Path(tmpdir) / "mixed_handles.csv"
            sample.write_text(
                '"4","1","Mon Apr 06 22:19:49 PDT 2009","NO_QUERY","u1","@australiafan visiting Australia next week"\n'
                '"4","2","Tue Apr 07 10:00:00 PDT 2009","NO_QUERY","u2","@australia hello there"\n',
                encoding="utf-8",
            )
            proc = subprocess.run(
                [sys.executable, str(SCRIPTS / "extract_mentions.py"), str(sample), "australia"],
                check=True,
                capture_output=True,
                text=True,
            )
            timestamps = [line for line in proc.stdout.splitlines() if line]
            self.assertEqual(timestamps, ["Mon Apr 06 22:19:49 PDT 2009"])


if __name__ == "__main__":
    unittest.main()
