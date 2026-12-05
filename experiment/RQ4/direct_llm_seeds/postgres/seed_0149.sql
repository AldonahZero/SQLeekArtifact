CREATE TYPE comp5 AS (a int, b text); SELECT textout(textin((ROW(1,'x')::comp5)::text));
