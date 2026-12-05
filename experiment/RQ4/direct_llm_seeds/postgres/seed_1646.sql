CREATE TYPE comp12 AS (a int, b text); SELECT textout((SELECT ROW(10,'sub')::comp12::text)::text);
