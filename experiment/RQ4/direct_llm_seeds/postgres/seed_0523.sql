CREATE TYPE mycomp AS (a int, b text); SELECT textout((SELECT ROW(13, 'n')::mycomp)::text);
