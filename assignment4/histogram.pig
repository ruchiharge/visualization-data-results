%default INPUT 's3n://uw-cse-344-oregon.aws.amazon.com/cse344-test-file'
%default OUTPUT '/user/hadoop/histogram-test'
%default UDF_JAR 's3n://uw-cse-344-oregon.aws.amazon.com/myudfs.jar'
%default PARALLEL 20

REGISTER '$UDF_JAR';

raw = LOAD '$INPUT' USING TextLoader AS (line:chararray);
triples = FOREACH raw GENERATE FLATTEN(myudfs.RDFSplit3(line))
    AS (subject:chararray, predicate:chararray, object:chararray);

by_subject = GROUP triples BY subject PARALLEL $PARALLEL;
subject_counts = FOREACH by_subject GENERATE COUNT(triples) AS degree;
by_degree = GROUP subject_counts BY degree PARALLEL $PARALLEL;
histogram = FOREACH by_degree
    GENERATE group AS degree, COUNT(subject_counts) AS subject_count;

STORE histogram INTO '$OUTPUT' USING PigStorage();
