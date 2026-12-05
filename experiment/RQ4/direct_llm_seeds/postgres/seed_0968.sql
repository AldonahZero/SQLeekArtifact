CREATE TYPE comp12 AS (t text); SELECT textout(textin(ROW('a')::comp12::text)) FROM (SELECT 1) x;
