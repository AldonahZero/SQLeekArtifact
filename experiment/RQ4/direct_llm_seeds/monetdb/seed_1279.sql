CREATE TABLE t4 (val INT); INSERT INTO t4 VALUES (5), (10), (15); CREATE VIEW v4 AS SELECT val, val * 2 AS double_val FROM t4; SELECT * FROM v4 WHERE double_val > 15;
