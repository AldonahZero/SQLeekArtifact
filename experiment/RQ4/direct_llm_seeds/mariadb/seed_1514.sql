CREATE TABLE t1 (a ENUM('red','green','blue')); INSERT INTO t1 VALUES ('red'), ('blue'), (''); SELECT a, a+0 FROM t1;
