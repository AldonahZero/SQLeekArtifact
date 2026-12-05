CREATE TYPE mycomp AS (a int, b text); SELECT textout(ROW(6, 'u')::mycomp::text);
