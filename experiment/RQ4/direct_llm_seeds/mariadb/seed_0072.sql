CREATE TABLE t1 (c INT); INSERT INTO t1 VALUES (0); SELECT IF(c = 0, 'zero', 'nonzero') FROM t1;
