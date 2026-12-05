CREATE TABLE t1 (c INT); INSERT INTO t1 VALUES (5); SELECT IF(c > 3, 'big', 'small') FROM t1;
