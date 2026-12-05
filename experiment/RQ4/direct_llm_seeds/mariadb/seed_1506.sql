CREATE TABLE t1 (a CHAR(10)); INSERT INTO t1 VALUES ('x'), ('  pad  '), ('abcdefghij'); SELECT a, LENGTH(a) FROM t1;
