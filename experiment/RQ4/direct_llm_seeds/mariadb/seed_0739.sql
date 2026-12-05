CREATE TABLE t1 (a ENUM('x','y','z')); INSERT INTO t1 VALUES ('x'), ('z'), (NULL); SELECT a FROM t1;
