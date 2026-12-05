CREATE TYPE comp2 AS (x text, y text); SELECT textout(ROW('left', 'right')::comp2::text);
