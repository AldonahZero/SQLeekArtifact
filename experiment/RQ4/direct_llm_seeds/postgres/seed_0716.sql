CREATE TYPE comp AS (a int, b text); SELECT textout((SELECT c::text FROM (SELECT ROW(1, 'x')::comp AS c) AS s));
