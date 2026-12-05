CREATE TYPE my_comp AS (a int, b text); CREATE VIEW v AS SELECT ROW(3, 'z')::my_comp AS c; SELECT textout(c::text) FROM v;
