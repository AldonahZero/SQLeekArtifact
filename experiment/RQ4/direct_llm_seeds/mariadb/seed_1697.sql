CREATE TABLE t1 (c INT); INSERT INTO t1 VALUES (5); SELECT IF(c > 0, 'positive', 'non-positive') FROM t1;
