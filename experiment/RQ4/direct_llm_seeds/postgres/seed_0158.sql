CREATE TYPE comp5 AS (id int, name text); CREATE TABLE t5 (c comp5); INSERT INTO t5 VALUES (ROW(1, 'one')); SELECT textout(c::text) FROM t5;
