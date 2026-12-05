CREATE TYPE my_comp AS (a int, b text); SELECT textout((SELECT ROW(7, 't')::my_comp::text));
