CREATE TYPE comp13 AS (a int, b text); SELECT textout(ROW(1, 'x')::comp13::text) UNION ALL SELECT textout(ROW(2, 'y')::comp13::text);
