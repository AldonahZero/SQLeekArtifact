CREATE TYPE comp2 AS (x text, y text); SELECT textout(ROW('foo', 'bar')::comp2::text);
