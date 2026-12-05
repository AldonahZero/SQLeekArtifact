CREATE TYPE my_comp AS (a int, b text); SELECT textout(ROW(15, 'l')::my_comp::text) FROM (SELECT 1) a LEFT JOIN (SELECT 1) b ON false;
