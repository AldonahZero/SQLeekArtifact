CREATE TYPE comp_a AS (x int, y text); SELECT textout(ROW(1, 'abc')::comp_a::text);
