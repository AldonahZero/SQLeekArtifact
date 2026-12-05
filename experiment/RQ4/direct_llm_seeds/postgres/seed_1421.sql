CREATE TYPE comp10 AS (a int, b text); SELECT textout((SELECT ROW(1, 'subquery')::comp10::text));
