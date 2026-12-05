CREATE TYPE my_comp AS (a int, b text); SELECT textout(ROW(17, 'j')::my_comp::text) FROM (SELECT 1) a WHERE 1 IN (SELECT 1);
