# Reference results

These aggregate results were generated from the original course-prepared gzip dataset during the 2026 portfolio refactor. The raw archive is not redistributed.

A key correctness improvement in the refactor is CSV parsing: the original exploratory shell commands used `awk -F','`, which is convenient but does not correctly handle quoted tweet text containing commas. The public project keeps the Unix pipeline style but uses Python's standard `csv` module at the parsing boundary.

Because of that fix, some keyword/mention counts differ slightly from the legacy notebook/report. The checked-in results are from the CSV-safe parser.
