CREATE TYPE mycomp AS (n numeric, t text); SELECT textout(textin(ROW(1.5,'val')::mycomp::text));
