CREATE TABLE t6 (id INT, val INT); INSERT INTO t6 VALUES (1, 100), (2, 200); CREATE VIEW v6 AS SELECT id, val * 2 AS double_val FROM t6; SELECT * FROM v6 WHERE double_val > 150;
