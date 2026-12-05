CREATE TYPE mycomp AS (a int, b text); SELECT textout(ROW(1, 'row')::mycomp::text::text);
