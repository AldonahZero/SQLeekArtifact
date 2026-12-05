CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(1, 'x')::comp::text) FROM (SELECT 1) s(a) WHERE a = 1;
