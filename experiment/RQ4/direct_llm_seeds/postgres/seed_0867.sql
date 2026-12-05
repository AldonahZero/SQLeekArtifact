CREATE TYPE comp AS (a int, b text); SELECT textout(c::text) FROM (VALUES (ROW(1, 'x')::comp), (ROW(2, 'y')::comp)) AS t(c);
