CREATE TYPE my_comp AS (a int, b text); SELECT textout((SELECT c::text FROM (VALUES (ROW(3, 'z')::my_comp)) AS t(c)));
