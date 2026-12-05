CREATE TYPE withnull2 AS (a int, b text); SELECT textout(textin(ROW(1, NULL)::withnull2::text));
