CREATE TABLE t1 (a INT); INSERT INTO t1 VALUES (0); SELECT IF(a = 0, 'zero', 'nonzero') FROM t1;
