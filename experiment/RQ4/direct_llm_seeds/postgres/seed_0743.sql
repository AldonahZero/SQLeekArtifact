CREATE TYPE comp13 AS (a text); SELECT textout(ROW('quoted ''text''')::comp13::text);
