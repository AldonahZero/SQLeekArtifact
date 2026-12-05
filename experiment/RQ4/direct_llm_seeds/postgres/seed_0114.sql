CREATE TYPE comp9 AS (a int, b text); SELECT textout((SELECT (ROW(1, 'q')::comp9)::text)::textin);
