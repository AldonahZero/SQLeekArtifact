CREATE TYPE my_comp AS (a int, b text); SELECT textout(ROW(16, 'k')::my_comp::text) FROM (SELECT 1) a CROSS JOIN (SELECT 1) b;
