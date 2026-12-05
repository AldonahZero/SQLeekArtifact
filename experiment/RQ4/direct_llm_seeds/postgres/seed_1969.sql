CREATE TYPE comp14 AS (a int, b text); SELECT textout((SELECT ROW(1,'x')::comp14)::text);
