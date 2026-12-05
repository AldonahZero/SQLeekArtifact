CREATE TYPE comp9 AS (a int, b int); SELECT (ROW(1, 2)::comp9)::text;
