CREATE TYPE withnull AS (a int, b text); SELECT textout(textin(ROW(NULL, NULL)::withnull::text));
