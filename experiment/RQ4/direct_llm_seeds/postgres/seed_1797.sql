CREATE TYPE comp17 AS (a int, b text); SELECT textout(textin(ROW(7,'union')::comp17::text)) UNION ALL SELECT textout(textin(ROW(8,'union')::comp17::text));
