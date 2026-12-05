CREATE TABLE t11 (id INT, val INT); INSERT INTO t11 VALUES (1, 100), (2, 200); SELECT id, val, val / 10 AS tenth FROM t11;
