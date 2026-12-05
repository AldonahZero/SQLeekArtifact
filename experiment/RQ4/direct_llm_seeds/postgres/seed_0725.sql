CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(1, 'x')::comp::text) FROM (VALUES (1)) AS v(x) WHERE x = 1;
