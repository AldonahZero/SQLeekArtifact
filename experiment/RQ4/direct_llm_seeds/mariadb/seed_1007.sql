CREATE TABLE t7 (a TEXT); INSERT INTO t7 VALUES ('short'),(REPEAT('x',1000)),(''),('multi\nline'); SELECT a FROM t7;
