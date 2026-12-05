CREATE TYPE my_comp AS (a int, b text); SELECT textout(c::text) FROM (VALUES (ROW(1, 'a')::my_comp), (ROW(2, 'b')::my_comp)) AS t(c);
