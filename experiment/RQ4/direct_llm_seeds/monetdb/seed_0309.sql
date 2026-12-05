CREATE TABLE t9 (a INT, b INT); INSERT INTO t9 VALUES (1, 2), (3, 4); SELECT a, b, a + b AS total FROM t9 ORDER BY total;
