CREATE TABLE t11 (c ENUM('a','b','c')); INSERT INTO t11 VALUES ('a'), ('c'), (NULL); SELECT c FROM t11;
