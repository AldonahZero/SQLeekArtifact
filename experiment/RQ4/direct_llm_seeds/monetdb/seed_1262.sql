CREATE TABLE t12 (a INT, b INT); INSERT INTO t12 VALUES (1, 2), (3, 4); SELECT a + b AS sum, a - b AS diff FROM t12;
