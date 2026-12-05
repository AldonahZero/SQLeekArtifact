CREATE TYPE my_comp AS (a int, b text); SELECT textout(ROW(1, 'x')::my_comp::text) FROM (SELECT 1) s WHERE 1=1 AND 2=2;
