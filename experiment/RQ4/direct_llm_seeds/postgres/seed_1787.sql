CREATE TYPE comp7 AS (t text); SELECT textout(textin(ROW('only')::comp7::text));
