CREATE TYPE comp_a AS (x int, y text); SELECT textout(ROW(1, 'one')::comp_a::text);
