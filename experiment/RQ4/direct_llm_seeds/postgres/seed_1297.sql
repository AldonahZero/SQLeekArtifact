CREATE TYPE comp AS (x int, y text); SELECT textout(textin(ROW(1, 'one')::comp::text)) FROM generate_series(1,3);
