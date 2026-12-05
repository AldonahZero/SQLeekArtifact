CREATE TYPE my_comp AS (a int, b text); SELECT textout(c::text) FROM (SELECT ROW(4, 'w')::my_comp AS c) sub;
