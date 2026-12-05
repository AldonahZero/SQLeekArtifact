CREATE TYPE my_comp AS (a int, b text); CREATE VIEW v AS SELECT c::text AS ct FROM (VALUES (ROW(1, 'a')::my_comp)) AS t(c); SELECT textout(ct) FROM v;
