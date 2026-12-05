CREATE TYPE comp AS (a int, b text); SELECT textout((SELECT ROW(7, 'seven')::comp)::text);
