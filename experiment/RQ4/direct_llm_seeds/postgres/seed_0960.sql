CREATE TYPE comp4 AS (n int, t text); SELECT textout(textin(ROW(42, 'answer')::comp4::text));
