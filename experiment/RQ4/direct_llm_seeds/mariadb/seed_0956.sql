CREATE TABLE t1 (a CHAR(10)); INSERT INTO t1 VALUES ('abc'), ('  pad  '), (''), (NULL); SELECT a FROM t1;
