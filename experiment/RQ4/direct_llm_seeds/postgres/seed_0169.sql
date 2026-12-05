CREATE TYPE comp10 AS (a text); CREATE TABLE t10 (c comp10); INSERT INTO t10 VALUES (ROW('alpha')), (ROW('beta')); SELECT textout(c::text) FROM t10 ORDER BY c::text;
