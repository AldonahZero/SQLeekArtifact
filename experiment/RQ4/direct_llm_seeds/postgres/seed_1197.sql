CREATE TYPE mycomp AS (a int, b text); SELECT textout(ROW(15, 'tab	here')::mycomp::text);
