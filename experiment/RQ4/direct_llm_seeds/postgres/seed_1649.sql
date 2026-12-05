CREATE TYPE comp13 AS (a int, b text); SELECT textout(ROW(11, 'unicode é')::comp13::text::text);
