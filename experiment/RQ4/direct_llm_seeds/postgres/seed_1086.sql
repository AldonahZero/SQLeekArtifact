CREATE TYPE comp_f AS (a int, b int); SELECT textout(ROW(1, 2)::comp_f::text) FROM (SELECT 1) AS sub;
