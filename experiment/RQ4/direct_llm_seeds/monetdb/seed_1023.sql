CREATE TABLE t23 (a INT, b INT); INSERT INTO t23 VALUES (1, 2), (3, 4); SELECT a, b, a * b AS prod FROM t23 WHERE a * b > 2;
