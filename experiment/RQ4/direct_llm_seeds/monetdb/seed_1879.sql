CREATE TABLE t4 (a INT, b INT); INSERT INTO t4 VALUES (1, 2), (3, 4), (5, 6); CREATE VIEW v4 AS SELECT a + b AS sum_ab, a * b AS prod_ab FROM t4; SELECT * FROM v4 WHERE sum_ab > 5 ORDER BY sum_ab;
