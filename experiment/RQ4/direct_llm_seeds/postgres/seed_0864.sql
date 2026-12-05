CREATE TYPE comp AS (a int, b text); CREATE VIEW v AS SELECT ROW(1, 'x')::comp AS c; SELECT textout(c::text) FROM v;
