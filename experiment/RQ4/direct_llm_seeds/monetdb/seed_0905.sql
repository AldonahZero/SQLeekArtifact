CREATE TABLE t5 (val INT); INSERT INTO t5 VALUES (5), (10), (15); CREATE VIEW v5 AS SELECT val, val * 2 AS double_val FROM t5; SELECT * FROM v5 WHERE double_val > 10;
