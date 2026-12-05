CREATE TYPE comp_x AS (i int, t text); SELECT (SELECT ROW(1, 'inner')::comp_x::text) FROM (SELECT 1) AS sub;
