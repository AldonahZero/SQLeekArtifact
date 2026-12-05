CREATE TYPE comp AS (a int, b text); SELECT (SELECT (ROW(1, 'x')::comp)::text);
