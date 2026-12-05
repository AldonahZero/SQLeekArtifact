CREATE TYPE comp18 AS (a int, b text); SELECT textout(textin(ROW(9,'order')::comp18::text)) ORDER BY 1;
