CREATE TYPE comp16 AS (t text); SELECT textout(textin(ROW('f')::comp16::text)) ORDER BY 1;
