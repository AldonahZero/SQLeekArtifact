CREATE TABLE t1 (a INT); INSERT INTO t1 VALUES (5); SELECT IF(a>0, 'positive', 'non-positive') FROM t1;
