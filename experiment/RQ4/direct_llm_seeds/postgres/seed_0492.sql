CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(1, 'a')::comp::text) WHERE EXISTS (SELECT 1);
