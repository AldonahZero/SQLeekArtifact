CREATE TYPE comp17 AS (a int, b text); SELECT textout(ROW(1, 'x')::comp17::text) FROM generate_series(1,3);
