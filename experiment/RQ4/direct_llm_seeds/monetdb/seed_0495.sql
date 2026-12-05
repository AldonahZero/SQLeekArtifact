CREATE TABLE t20 (a INT, b INT); INSERT INTO t20 VALUES (1, 2), (3, 4); SELECT a, b, a+b AS sum, a*b AS prod FROM t20;
