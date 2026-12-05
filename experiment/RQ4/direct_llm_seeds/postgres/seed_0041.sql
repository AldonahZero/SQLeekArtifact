CREATE TYPE my_comp AS (id int, name text); CREATE VIEW v AS SELECT ROW(1, 'carol')::my_comp AS c; SELECT textout(c::text) FROM v;
