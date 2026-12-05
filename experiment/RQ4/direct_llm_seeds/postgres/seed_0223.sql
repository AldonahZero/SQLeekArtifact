CREATE TYPE comp AS (a int, b text); SELECT textout((SELECT ROW(1, 'sub')::comp::text));
