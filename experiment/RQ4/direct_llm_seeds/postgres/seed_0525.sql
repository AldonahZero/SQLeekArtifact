CREATE TYPE mycomp AS (a int, b text); SELECT textout((SELECT ROW(15, 'l')::mycomp)::text);
