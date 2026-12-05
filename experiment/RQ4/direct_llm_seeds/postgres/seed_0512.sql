CREATE TYPE mycomp AS (a int, b text); SELECT textout((SELECT ROW(2, 'y')::mycomp)::text);
