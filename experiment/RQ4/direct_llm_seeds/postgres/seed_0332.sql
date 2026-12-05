CREATE TYPE pair AS (x text, y text); SELECT textout(ROW('left', 'right')::pair::text);
