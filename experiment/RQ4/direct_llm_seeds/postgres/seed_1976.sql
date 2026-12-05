CREATE TYPE pair AS (a int, b text); SELECT (ROW(1, 'x')::pair)::text;
