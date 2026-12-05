CREATE TYPE comp2 AS (x text, y text); SELECT textout(ROW('hello', 'world')::comp2::text);
