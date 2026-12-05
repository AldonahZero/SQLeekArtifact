CREATE TABLE t1 (id INT PRIMARY KEY, val INT, grp INT);
CREATE TABLE t2 (id INT PRIMARY KEY, t1_id INT, note VARCHAR(50));
INSERT INTO t1 VALUES (1, 10, 100), (2, 20, 100), (3, 30, 200), (4, 40, 200);
INSERT INTO t2 VALUES (1, 1, 'a'), (2, 1, 'b'), (3, 2, 'c'), (4, 3, 'd'), (5, 4, 'e');
CREATE VIEW v1 AS
SELECT t1.id AS t1_id, t1.val AS t1_val, t1.grp AS t1_grp,
       (SELECT COUNT(*) FROM t2 WHERE t2.t1_id = t1.id) AS cnt,
       (SELECT MAX(t2.note) FROM t2 WHERE t2.t1_id = t1.id) AS max_note
FROM t1
WHERE t1.val > (SELECT AVG(t1_inner.val) FROM t1 AS t1_inner WHERE t1_inner.grp = t1.grp);
SELECT v1.t1_id, v1.t1_val, v1.t1_grp, v1.cnt, v1.max_note,
       (SELECT COUNT(*) FROM t2 WHERE t2.t1_id = v1.t1_id) AS cnt2,
       v1.t1_val + v1.cnt AS combined
FROM v1
WHERE v1.cnt > 0
ORDER BY v1.t1_id;
