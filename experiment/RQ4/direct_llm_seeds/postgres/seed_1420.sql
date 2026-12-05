CREATE TYPE comp9 AS (a int, b text); CREATE VIEW v AS SELECT ROW(1, 'view')::comp9::text AS t; SELECT textout(t) FROM v;
