CREATE TABLE t1 (a INT, b INT);
INSERT INTO t1 VALUES (1, 10), (2, 20), (3, 30);
CREATE VIEW v1 AS SELECT a, b, (SELECT MAX(b) FROM t1 t2 WHERE t2.a <= t1.a) AS max_b FROM t1;
SELECT a, b, max_b FROM v1 WHERE max_b > 10;
