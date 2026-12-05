CREATE TYPE pair AS (x text, y text); SELECT textout(textin(ROW('left', 'right')::pair::text));
