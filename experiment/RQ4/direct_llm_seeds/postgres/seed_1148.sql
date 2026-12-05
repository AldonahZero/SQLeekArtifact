CREATE TYPE my_comp AS (a int, b text); SELECT textout(ROW(18, 'i')::my_comp::text) FROM (SELECT 1) a WHERE EXISTS (SELECT 1 FROM (SELECT 1) b);
