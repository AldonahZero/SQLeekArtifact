CREATE TYPE comp13 AS (a text, b text); SELECT textout((SELECT (ROW('inner', 'outer')::comp13)::text));
