CREATE TYPE mycomp AS (a int, b text); SELECT textout(ROW(5, NULL)::mycomp::text);
