CREATE TYPE my_comp AS (a int, b text); SELECT textout(ROW(20, 'g')::my_comp::text) FROM (SELECT 1) a GROUP BY 1;
