CREATE TABLE t1 (a INT, b VARCHAR(10)); INSERT INTO t1 VALUES (1,'one'), (2,'two'), (NULL,NULL); SELECT a, b, COALESCE(b,'missing') FROM t1;
