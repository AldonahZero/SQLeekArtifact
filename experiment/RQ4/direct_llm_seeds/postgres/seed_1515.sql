CREATE TYPE my_comp AS (a int, b text); SELECT textout(c::text) FROM (SELECT ROW(1, 'x')::my_comp AS c) AS sub;
