CREATE TYPE mycomp AS (a int, b text); SELECT textout(ROW(8, 'unicode é')::mycomp::text);
