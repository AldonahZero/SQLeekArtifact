CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(7, 'seven')::comp::text);
