# Assignment 4 scripts

Run these commands on the EMR master node with Pig installed. The scripts use
the course's S3 locations and the `RDFSplit3` UDF.

## `example.pig`

Runs on the small test file by default (Problem 0). For Problem 1:

```bash
pig -param INPUT=s3n://uw-cse-344-oregon.aws.amazon.com/btc-2010-chunk-000 -param OUTPUT=/user/hadoop/example-chunk000 example.pig
```

## `histogram.pig`

Computes `(degree, number-of-subjects)` rows. It defaults to the small test
file (Problem 2A). Run it with:

```bash
pig -param OUTPUT=/user/hadoop/histogram-test histogram.pig
```

For Problem 2B, use:

```bash
pig -param INPUT=s3n://uw-cse-344-oregon.aws.amazon.com/btc-2010-chunk-000 -param OUTPUT=/user/hadoop/histogram-chunk000 histogram.pig
```

For Problem 4, use the wildcard input:

```bash
pig -param INPUT='s3n://uw-cse-344-oregon.aws.amazon.com/btc-2010-chunk-*' -param OUTPUT=/user/hadoop/histogram-full histogram.pig
```

Use a new `OUTPUT` directory for each run; Pig will not overwrite an existing
output. The small test file should produce the two points `(1,1)` and `(3,333)`.
Count the stored points with:

```bash
hadoop fs -cat /user/hadoop/histogram-test/part-* | wc -l
```

To make the scatter plot, copy the stored part files to a local TSV file, then
run:

```bash
hadoop fs -getmerge /user/hadoop/histogram-test histogram.tsv
python plot_histogram.py histogram.tsv
```

## `paths2.pig`

Defaults to the `chunk-000` file and finds two-edge paths through
`rdfabout.com`. For the assignment's test-file check, run:

```bash
pig -param INPUT=s3n://uw-cse-344-oregon.aws.amazon.com/cse344-test-file -param FILTER_PATTERN='.*business.*' -param JOIN_FIELD=subject -param OUTPUT=/user/hadoop/paths2-test paths2.pig
```

For the `chunk-000` run, keep the defaults. Count output rows with:

```bash
hadoop fs -cat /user/hadoop/paths2-chunk000/part-* | wc -l
```

All `OUTPUT` paths above are examples. Pick a different, unused directory for
each run. These scripts are prepared for the course's legacy EMR/Pig setup; no
cluster was started and no AWS charges were incurred here.
