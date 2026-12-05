CREATE TABLE t15 (a SET('a','b','c')); INSERT INTO t15 VALUES (''),('a'),('a,c'); SELECT a FROM t15;
