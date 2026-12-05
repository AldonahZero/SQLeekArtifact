CREATE TYPE comp AS (a int, b text); SELECT textout(textin(ROW(1, 'x')::comp::text));
