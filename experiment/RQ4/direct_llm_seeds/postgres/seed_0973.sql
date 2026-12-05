CREATE TYPE comp17 AS (t text); SELECT textout(textin(ROW('g')::comp17::text)) LIMIT 1;
