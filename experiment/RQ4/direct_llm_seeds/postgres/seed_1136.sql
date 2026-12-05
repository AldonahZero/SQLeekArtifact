CREATE TYPE my_comp AS (a int, b text); SELECT textout(ROW(5, 'v')::my_comp::text) FROM (SELECT 1) t;
