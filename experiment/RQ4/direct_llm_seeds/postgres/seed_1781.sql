CREATE TYPE comp1 AS (a int, b text); SELECT textout(textin(ROW(1, 'x')::comp1::text));
