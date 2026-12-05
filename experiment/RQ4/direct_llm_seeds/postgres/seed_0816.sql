CREATE TYPE comp2 AS (a int, b text); SELECT textout((SELECT ROW(1, 'subquery')::comp2)::text);
