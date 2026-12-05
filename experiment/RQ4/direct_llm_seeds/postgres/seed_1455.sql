CREATE TYPE comp AS (a int, b text); SELECT (ROW(1, 'x')::comp)::text;
