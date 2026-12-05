CREATE TYPE mycomp AS (a int, b text); SELECT textout((ROW(7, 't')::mycomp)::text);
