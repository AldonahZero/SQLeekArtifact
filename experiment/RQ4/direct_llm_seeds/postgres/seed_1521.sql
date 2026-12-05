CREATE TYPE my_comp AS (a int, b text); SELECT textout(ROW(1, 'x')::my_comp::text) FROM (VALUES (1),(2)) AS t(n);
