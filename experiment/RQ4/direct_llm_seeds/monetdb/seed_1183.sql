CREATE TABLE t8 (a INT, b INT); INSERT INTO t8 VALUES (1, 2), (3, 4); SELECT a, b, a + b AS sum FROM t8;
