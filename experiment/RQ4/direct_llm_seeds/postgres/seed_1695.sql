CREATE TYPE comp AS (a int, b text); CREATE VIEW v AS SELECT ROW(7, 'seven')::comp AS c; SELECT textout((c).b) FROM v;
