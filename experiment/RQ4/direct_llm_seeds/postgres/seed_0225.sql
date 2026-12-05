CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(1, 'x')::comp::text) WHERE EXISTS (SELECT 1 FROM (SELECT ROW(1, 'x')::comp) t);
