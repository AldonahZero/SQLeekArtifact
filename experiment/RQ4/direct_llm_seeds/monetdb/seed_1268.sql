CREATE TABLE t18 (a INT, b INT); INSERT INTO t18 VALUES (1, 2), (3, 4); SELECT a, b, a * b AS product FROM t18 WHERE a * b > 2;
