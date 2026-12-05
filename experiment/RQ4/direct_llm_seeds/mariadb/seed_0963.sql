CREATE TABLE t1 (a ENUM('red','green','blue')); INSERT INTO t1 VALUES ('red'), ('blue'), (NULL); SELECT a FROM t1;
