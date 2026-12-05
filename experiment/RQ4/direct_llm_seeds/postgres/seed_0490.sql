CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(1, 'a')::comp::text) UNION ALL SELECT textout(ROW(2, 'b')::comp::text);
