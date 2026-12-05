CREATE TYPE comp_a AS (x int, y text); SELECT ROW(1, 'hello')::comp_a::text;
