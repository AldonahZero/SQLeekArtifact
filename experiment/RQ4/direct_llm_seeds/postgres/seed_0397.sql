CREATE TYPE comp12 AS (a text, b text); SELECT textout(ROW('first', 'second')::comp12::text) FROM generate_series(1, 3);
