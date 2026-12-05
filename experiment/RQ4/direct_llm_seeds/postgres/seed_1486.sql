CREATE TYPE mycomp AS (a int, b text); SELECT textout(textin(ROW(1, 'one')::mycomp::text));
