CREATE TABLE t17 (id INT, name VARCHAR(10)); INSERT INTO t17 VALUES (1, 'a'), (2, 'b'); SELECT id, name FROM t17 WHERE id IN (SELECT id FROM t17 WHERE name = 'a');
