CREATE TABLE t1 (a SET('a','b','c')); INSERT INTO t1 VALUES (''), ('a'), ('a,c'), ('a,b,c'); SELECT a FROM t1;
