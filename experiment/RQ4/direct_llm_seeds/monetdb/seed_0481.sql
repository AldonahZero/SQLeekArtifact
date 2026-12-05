CREATE TABLE t6 (id INT, val INT); INSERT INTO t6 VALUES (1, 100), (2, 200); SELECT id, val, val * 2 AS double_val FROM t6 WHERE val > 100;
