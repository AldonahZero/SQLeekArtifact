CREATE TYPE comp_r AS (x int, y text); SELECT (ROW(5, 'sub')::comp_r).y::text;
