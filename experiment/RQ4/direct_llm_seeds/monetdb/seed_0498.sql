CREATE TABLE t23 (id INT, val INT); INSERT INTO t23 VALUES (1, 10), (2, 20); SELECT id, val, val * 1.5 AS calc FROM t23;
