CREATE TABLE t20 (a SET('a','b','c')); INSERT INTO t20 VALUES (''),('a'),('a,b'),('a,b,c'); SELECT a FROM t20;
