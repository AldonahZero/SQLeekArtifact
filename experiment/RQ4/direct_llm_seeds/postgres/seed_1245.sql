CREATE TYPE my_comp AS (a int, b text); SELECT textout((SELECT ROW(2, 'y')::my_comp::text));
