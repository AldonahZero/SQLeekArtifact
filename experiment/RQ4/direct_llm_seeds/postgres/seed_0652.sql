CREATE TYPE comp_b AS (a int, b text); SELECT (ROW(42, 'world')::comp_b)::text;
