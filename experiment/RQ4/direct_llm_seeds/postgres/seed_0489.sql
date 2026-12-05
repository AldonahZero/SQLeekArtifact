CREATE TYPE comp AS (a int, b text); SELECT textout((SELECT c::text FROM (SELECT ROW(5, 'five')::comp AS c) q));
