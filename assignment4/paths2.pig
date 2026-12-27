%default INPUT 's3n://uw-cse-344-oregon.aws.amazon.com/btc-2010-chunk-000'
%default OUTPUT '/user/hadoop/paths2-chunk000'
%default UDF_JAR 's3n://uw-cse-344-oregon.aws.amazon.com/myudfs.jar'
%default PARALLEL 10
%default FILTER_PATTERN '.*rdfabout\\.com.*'
%default JOIN_FIELD object

REGISTER '$UDF_JAR';

raw = LOAD '$INPUT' USING TextLoader AS (line:chararray);
triples = FOREACH raw GENERATE FLATTEN(myudfs.RDFSplit3(line))
    AS (subject:chararray, predicate:chararray, object:chararray);

subgraph = FILTER triples BY subject MATCHES '$FILTER_PATTERN';
left_edges = FOREACH subgraph
    GENERATE subject AS subject, predicate AS predicate, object AS object;
right_edges = FOREACH subgraph
    GENERATE subject AS subject2, predicate AS predicate2, object AS object2;

joined = JOIN left_edges BY $JOIN_FIELD, right_edges BY subject2
    PARALLEL $PARALLEL;
paths = FOREACH joined GENERATE
    left_edges::subject AS subject,
    left_edges::predicate AS predicate,
    left_edges::object AS object,
    left_edges::object AS subject2,
    right_edges::predicate2 AS predicate2,
    right_edges::object2 AS object2;
unique_paths = DISTINCT paths;

STORE unique_paths INTO '$OUTPUT' USING PigStorage();
