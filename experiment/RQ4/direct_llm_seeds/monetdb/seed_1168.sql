CREATE TABLE t18 (id INT, name VARCHAR(20)); INSERT INTO t18 VALUES (1, 'John'), (2, 'Jane'); SELECT id, name FROM t18 WHERE name LIKE 'J%';
