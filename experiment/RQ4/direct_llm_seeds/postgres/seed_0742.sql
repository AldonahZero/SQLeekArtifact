CREATE TYPE comp12 AS (a int); SELECT textout(ROW(42)::comp12::text) WHERE EXISTS (SELECT 1);
