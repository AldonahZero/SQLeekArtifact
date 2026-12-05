CREATE TABLE t21 (s VARCHAR(20)); INSERT INTO t21 VALUES ('apple'), ('banana'); SELECT s, REPLACE(s, 'a', 'A') AS replaced FROM t21;
