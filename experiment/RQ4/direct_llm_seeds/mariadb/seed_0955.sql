CREATE TABLE t1 (a VARCHAR(50)); INSERT INTO t1 VALUES ('hello'), (''), (NULL), ('multi word string'), ('quote''s'); SELECT a FROM t1;
