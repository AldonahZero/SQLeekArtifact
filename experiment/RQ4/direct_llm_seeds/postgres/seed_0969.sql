CREATE TYPE comp13 AS (t text); SELECT textout(textin(ROW('b')::comp13::text)) WHERE EXISTS (SELECT 1);
