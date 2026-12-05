CREATE TABLE t5 (a INT, b INT); INSERT INTO t5 VALUES (1, 2), (3, 4); SELECT a, b, a + b AS sum FROM t5;
