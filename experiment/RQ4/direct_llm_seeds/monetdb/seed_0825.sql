CREATE TABLE t25 (id INT, amount INT); INSERT INTO t25 VALUES (1, 100), (2, 200); SELECT id, amount, amount * 2 AS double_amount FROM t25;
