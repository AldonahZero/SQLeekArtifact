CREATE TYPE comp15 AS (a text); SELECT textout(ROW('x')::comp15::text) FROM generate_series(1,3);
