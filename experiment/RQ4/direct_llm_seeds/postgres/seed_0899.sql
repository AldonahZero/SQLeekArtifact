CREATE TYPE comp_s AS (a int, b text); SELECT textout(ROW(1, 'one')::comp_s::text) FROM generate_series(1,1);
