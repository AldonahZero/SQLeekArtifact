CREATE TABLE t1 (a INT); INSERT INTO t1 VALUES (1), (2), (3); SELECT a, IF(a > 1, 'big', 'small') FROM t1;
