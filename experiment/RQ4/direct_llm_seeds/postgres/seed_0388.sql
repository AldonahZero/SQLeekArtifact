CREATE TYPE comp3 AS (n int, s text, t text); SELECT textout(ROW(42, 'hello', 'world')::comp3::text);
