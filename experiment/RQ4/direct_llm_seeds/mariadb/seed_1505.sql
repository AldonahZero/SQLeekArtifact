CREATE TABLE t1 (a VARCHAR(50)); INSERT INTO t1 VALUES (''), ('hello'), ('a b c'), ('line1\nline2'), ('quote''s'), ('unicode: éèê'); SELECT a FROM t1;
