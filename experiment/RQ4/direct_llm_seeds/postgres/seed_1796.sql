CREATE TYPE comp16 AS (a int, b text); SELECT textout(textin(ROW(6,'case')::comp16::text)) WHERE EXISTS (SELECT 1);
