CREATE TYPE mycomp AS (a int, b text); SELECT textout((SELECT ROW(11, 'p')::mycomp)::text);
