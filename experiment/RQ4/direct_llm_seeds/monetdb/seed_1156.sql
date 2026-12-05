CREATE TABLE t6 (id INT, txt VARCHAR(50)); INSERT INTO t6 VALUES (1, 'hello'), (2, 'world'); SELECT id, UPPER(txt) AS upper_txt FROM t6;
