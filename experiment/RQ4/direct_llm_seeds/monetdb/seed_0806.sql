CREATE TABLE t6 (id INT, amount DECIMAL(10,2)); INSERT INTO t6 VALUES (1, 100.50), (2, 200.75); SELECT id, amount * 1.1 AS increased FROM t6;
