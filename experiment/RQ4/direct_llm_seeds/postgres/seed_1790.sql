CREATE TYPE comp10 AS (a int, b text); SELECT textout(textin((SELECT ROW(1,'sub')::comp10)::text));
