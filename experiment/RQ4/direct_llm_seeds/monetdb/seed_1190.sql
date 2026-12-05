CREATE TABLE t15 (id INT, name VARCHAR(10)); INSERT INTO t15 VALUES (1, 'x'), (2, 'y'); SELECT id, name FROM t15 WHERE name LIKE 'x%';
