CREATE TYPE comp2 AS (x text, y int); SELECT (ROW('abc', 42)::comp2)::text;
