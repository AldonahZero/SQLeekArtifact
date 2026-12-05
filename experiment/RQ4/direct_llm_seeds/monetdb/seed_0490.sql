CREATE TABLE t15 (s VARCHAR(10)); INSERT INTO t15 VALUES ('abc'), ('def'); SELECT s || 'xyz' AS concat FROM t15;
