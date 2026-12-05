CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(1, 'a')::comp::text) FROM generate_series(1,3);
