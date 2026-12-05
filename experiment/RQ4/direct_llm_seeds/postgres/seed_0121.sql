CREATE TYPE comp10 AS (a int, b text); SELECT textout((ROW(1, 'x')::comp10)::text::textin);
