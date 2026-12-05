CREATE TABLE t16 (id INT, val INT); INSERT INTO t16 VALUES (1, 100), (2, 200); SELECT id, val, val / 10 AS tenth FROM t16;
