CREATE TYPE mycomp AS (a int, b text); SELECT (ROW(1, 'x')::mycomp)::text;
