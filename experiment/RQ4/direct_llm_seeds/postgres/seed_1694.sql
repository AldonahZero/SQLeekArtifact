CREATE TYPE comp AS (a int, b text); CREATE VIEW v AS SELECT ROW(6, 'six')::comp AS c; SELECT textout(c::text) FROM v;
