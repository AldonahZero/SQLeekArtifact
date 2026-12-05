CREATE TYPE comp2 AS (x text, y text); SELECT textout(textin(ROW('a', 'b')::comp2::text));
