CREATE TYPE comp AS (a int, b text); SELECT textout((SELECT ROW(13, 'thirteen')::comp)::text) WHERE EXISTS (SELECT 1);
