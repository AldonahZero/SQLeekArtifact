CREATE TYPE comp18 AS (t text); SELECT textout(textin(ROW('h')::comp18::text)) OFFSET 0;
