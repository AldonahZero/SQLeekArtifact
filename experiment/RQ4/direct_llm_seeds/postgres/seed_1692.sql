CREATE TYPE comp AS (a int, b text); SELECT textout((SELECT ROW(4, 'four')::comp)::text);
