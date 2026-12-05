CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(1, 'x')::comp::text) UNION ALL SELECT textout(ROW(2, 'y')::comp::text);
