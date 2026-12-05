CREATE TYPE comp3 AS (n int, t text); SELECT textout(ROW(42, 'answer')::comp3::text);
