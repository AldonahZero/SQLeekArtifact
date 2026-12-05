CREATE TYPE my_comp AS (id int, name text); SELECT textout((SELECT c::text FROM (SELECT ROW(1, 'eve')::my_comp AS c) s));
