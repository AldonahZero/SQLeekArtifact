CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(5, 'five')::comp::text);
