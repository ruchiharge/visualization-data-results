%default INPUT 's3n://uw-cse-344-oregon.aws.amazon.com/cse344-test-file'
%default OUTPUT '/user/hadoop/example-results-test'
%default UDF_JAR 's3n://uw-cse-344-oregon.aws.amazon.com/myudfs.jar'
%default PARALLEL 50

REGISTER '$UDF_JAR';

-- load the test file into Pig
raw = LOAD '$INPUT' USING TextLoader AS (line:chararray);

-- parse each line into ntriples
ntriples = FOREACH raw GENERATE FLATTEN(myudfs.RDFSplit3(line)) AS (subject:chararray, predicate:chararray, object:chararray);

--group the n-triples by object column
objects = GROUP ntriples BY (object) PARALLEL $PARALLEL;

-- flatten the objects out (because group by produces a tuple of each object
-- in the first column, and we want each object ot be a string, not a tuple),
-- and count the number of tuples associated with each object
count_by_object = FOREACH objects GENERATE FLATTEN($0), COUNT($1) AS count;

--order the resulting tuples by their count in descending order
count_by_object_ordered = ORDER count_by_object BY count DESC PARALLEL $PARALLEL;

-- store the results in the folder /user/hadoop/example-results
STORE count_by_object_ordered INTO '$OUTPUT' USING PigStorage();
