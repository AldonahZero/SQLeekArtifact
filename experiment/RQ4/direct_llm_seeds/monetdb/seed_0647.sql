CREATE TABLE t22 (x INT, y INT); INSERT INTO t22 VALUES (1, 2), (3, 4); SELECT x, y, x + y AS sum FROM t22 WHERE x > 0 AND y > 0;
