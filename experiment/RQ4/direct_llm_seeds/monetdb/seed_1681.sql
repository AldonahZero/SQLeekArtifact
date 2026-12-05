CREATE TABLE t6 (s VARCHAR(10)); INSERT INTO t6 VALUES ('abc'), ('def'); CREATE VIEW v6 AS SELECT s || 'xyz' AS concat_str FROM t6; SELECT * FROM v6;
