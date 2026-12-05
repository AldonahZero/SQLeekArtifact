CREATE TYPE my_comp AS (a int, b text); SELECT textout((SELECT ROW(1, 'x')::my_comp)::text);
