CREATE TABLE t4 (name VARCHAR(10), age INT); INSERT INTO t4 VALUES ('Alice', 30), ('Bob', 25); SELECT name FROM t4 WHERE age = (SELECT MAX(age) FROM t4);
