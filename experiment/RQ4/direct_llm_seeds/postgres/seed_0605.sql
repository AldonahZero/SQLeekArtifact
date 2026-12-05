CREATE TYPE pair AS (x int, y text); SELECT textout(ROW(1, 'one')::pair::text);
