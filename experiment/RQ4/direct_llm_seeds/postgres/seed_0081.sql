CREATE TYPE pair AS (a int, b text); SELECT textout(ROW(1, 'one')::pair::text);
