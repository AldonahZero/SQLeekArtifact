CREATE TABLE t10 (id INT, txt VARCHAR(20)); INSERT INTO t10 VALUES (1, 'hello'), (2, 'world'); SELECT id, LENGTH(txt) AS len FROM t10;
