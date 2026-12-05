CREATE TYPE comp5 AS (a int, b int); SELECT (ROW(1,2)::comp5)::text;
