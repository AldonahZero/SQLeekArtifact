CREATE TYPE mycomp AS (a int, b text); SELECT textout(textin((SELECT ROW(1,'sub')::mycomp)::text));
