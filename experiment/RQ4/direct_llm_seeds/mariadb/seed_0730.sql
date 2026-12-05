CREATE TABLE t1 (a VARCHAR(50)); INSERT INTO t1 VALUES ('hello'), (''), (NULL), ('a b c'), ('日本語'); SELECT a FROM t1;
