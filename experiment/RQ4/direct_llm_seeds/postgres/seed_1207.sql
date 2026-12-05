CREATE TYPE comp_t AS (a int, b text); SELECT (ROW(1, 'x')::comp_t)::text;
