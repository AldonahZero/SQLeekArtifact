CREATE TABLE t3 (id INT, name VARCHAR(50)); INSERT INTO t3 VALUES (1, 'Alice'), (2, 'Bob'); CREATE VIEW v3 AS SELECT id, UPPER(name) AS upper_name FROM t3; SELECT * FROM v3 WHERE id = 2;
