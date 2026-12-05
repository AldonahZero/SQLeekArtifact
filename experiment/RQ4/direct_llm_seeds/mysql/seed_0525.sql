CREATE TABLE t1 (id INT, val INT);
INSERT INTO t1 VALUES (1, 100), (2, 200), (3, 300);
CREATE VIEW v1 AS SELECT id, val, (SELECT COUNT(*) FROM t1 t2 WHERE t2.id = t1.id) AS cnt FROM t1;
SELECT v1.id, v1.val, v1.cnt FROM v1 JOIN v1 v2 ON v1.id = v2.id;
