CREATE TABLE t12 (c SET('x','y','z')); INSERT INTO t12 VALUES ('x,z'), (''), (NULL); SELECT c FROM t12;
