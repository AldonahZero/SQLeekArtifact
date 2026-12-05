CREATE TYPE pair AS (x int, y text); SELECT (ROW(7, 'seven'))::pair::text;
