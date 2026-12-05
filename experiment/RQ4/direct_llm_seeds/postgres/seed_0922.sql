CREATE TYPE comp11 AS (t text); SELECT textout((SELECT ROW('subquery')::comp11::text));
