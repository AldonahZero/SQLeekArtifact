CREATE TYPE comp11 AS (a int, b text); SELECT textout((SELECT (ROW(2, 'y')::comp11)::text)::textin);
