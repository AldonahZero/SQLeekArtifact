CREATE TABLE t24 (id INT, val INT); INSERT INTO t24 VALUES (1, 10), (2, 20); SELECT id, val, val * 2 AS double_val FROM t24 ORDER BY id;
