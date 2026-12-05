CREATE TYPE my_comp AS (id int, name text); SELECT textout(ROW(1, 'mallory')::my_comp::text) FROM (VALUES (1)) AS t(x);
