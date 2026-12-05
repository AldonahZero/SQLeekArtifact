CREATE TYPE my_comp AS (a int, b text); SELECT textout(ROW(6, 'u')::my_comp::text) WHERE EXISTS (SELECT 1);
