CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(1, 'x')::comp::text) OFFSET 0;
