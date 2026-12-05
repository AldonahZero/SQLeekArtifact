CREATE TYPE mycomp AS (a int, b text); SELECT textout(ROW(14, 'back\slash')::mycomp::text);
