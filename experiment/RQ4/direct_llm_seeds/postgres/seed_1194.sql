CREATE TYPE mycomp AS (a int, b text); SELECT textout(ROW(12, 'a,b')::mycomp::text);
