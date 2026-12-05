CREATE TABLE t1 (c VARCHAR(100)); INSERT INTO t1 VALUES ('multi word string'); SELECT CONCAT(c, ' suffix') FROM t1;
