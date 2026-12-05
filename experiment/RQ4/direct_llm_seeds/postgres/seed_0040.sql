CREATE TYPE my_comp AS (id int, name text); SELECT textout((SELECT ROW(1, 'bob')::my_comp)::text);
