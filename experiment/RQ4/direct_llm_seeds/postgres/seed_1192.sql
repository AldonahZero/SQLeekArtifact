CREATE TYPE mycomp AS (a int, b text); SELECT textout((SELECT ROW(10, 'sub')::mycomp)::text);
