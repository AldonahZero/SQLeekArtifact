CREATE TYPE mycomp AS (a int, b text); SELECT textout(ROW(16, 'crhere')::mycomp::text);
