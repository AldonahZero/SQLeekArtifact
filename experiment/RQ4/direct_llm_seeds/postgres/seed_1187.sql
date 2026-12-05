CREATE TYPE mycomp AS (a int, b text); SELECT textout(ROW(NULL, 'nullint')::mycomp::text);
