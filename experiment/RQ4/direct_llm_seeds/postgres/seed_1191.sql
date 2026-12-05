CREATE TYPE mycomp AS (a int, b text); SELECT textout(ROW(9, repeat('z', 50))::mycomp::text);
