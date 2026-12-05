CREATE TYPE my_comp AS (id int, name text); SELECT textout(c::text) FROM (SELECT ROW(1, 'dave')::my_comp AS c) sub;
