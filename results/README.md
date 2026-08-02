# Benchmark Results

`benchmark_summary.csv` contains the timing results from the original final report. These results depend on the computer and database setup, so they should not be treated as a general ranking of PostgreSQL and MongoDB.

For the MongoDB doctor-hours task, the index reduced the number of documents checked from 30,069 to 731, but the runtime increased from 46 ms to 56 ms. This result is included because it shows that reducing the amount of data scanned does not always make a small local query faster.

To generate new results, load the same sample into both databases and rerun the notebooks. Raw `EXPLAIN` output can be saved in `results/explain/`, which is excluded from Git.
