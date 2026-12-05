CREATE TYPE mycomp AS (a int, b text); SELECT textout((SELECT ROW(9, 'r')::mycomp)::text);
