CREATE TABLE t5 (a VARCHAR(50)); INSERT INTO t5 VALUES ('hello'),(''),('a b c'),('line1\nline2'),('quote''s'); SELECT a FROM t5;
